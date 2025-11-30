import os
import json
import importlib.util
from typing import List

import pytest
import yaml
import requests

from src.testing.mock_llm import MockLLMClient, LLMTestUtils
from src.framework.utils import OllamaClient, GeminiClient, AzureOpenAIClient, OpenAIClient, BigModelClient


def load_test_cases() -> List[str]:
    base = os.path.join(os.getcwd(), "test_cases")
    paths: List[str] = []
    if os.path.isdir(base):
        for root, _, files in os.walk(base):
            for name in files:
                if name.endswith((".yaml", ".yml")):
                    paths.append(os.path.join(root, name))
    return sorted(paths)


@pytest.mark.parametrize("case_path", load_test_cases())
def test_llm_response(case_path, test_utils):
    with open(case_path, "r", encoding="utf-8") as f:
        spec = yaml.safe_load(f)

    # Determine if this test case is expected to fail
    filename = os.path.basename(case_path)
    should_fail = "_Failed" in filename or spec.get("expected_result") == "fail"

    # 获取context_data_file，支持根级别和corpus_spec中的字段
    data_path = spec.get("context_data_file") or (spec.get("corpus_spec") or {}).get("context_data_file")
    if not data_path:
        pytest.skip(f"测试用例 {case_path} 缺少context_data_file字段")
    if not os.path.isabs(data_path):
        data_path = os.path.join(os.getcwd(), data_path)

    with open(data_path, "r", encoding="utf-8") as cf:
        data = json.load(cf)
        
    # 处理不同的JSON结构：可能是直接数组，也可能是包含chunks键的对象
    if isinstance(data, list):
        chunks = data
    elif isinstance(data, dict) and "chunks" in data:
        chunks = data["chunks"]
    else:
        chunks = []

    context = "\n".join(str(chunk.get("content", "")) for chunk in chunks)

    # Global override: environment variable takes precedence over test case target_model
    target = os.getenv("TEST_LLM_TARGET", spec.get("target_model", "mock-llm"))
    embedding_model = spec.get("embedding_model")
    if isinstance(embedding_model, str) and ":" in embedding_model:
        # normalize provider-prefixed embedding model like "ollama:nomic-embed-text:latest"
        embedding_model = embedding_model.split(":", 1)[1]
    
    try:
        if isinstance(target, str) and target.startswith("ollama:"):
            client = OllamaClient(model=target.split(":", 1)[1], embedding_model=embedding_model)
        elif isinstance(target, str) and target.startswith("gemini:"):
            client = GeminiClient(model=target.split(":", 1)[1], embedding_model=embedding_model)
        elif isinstance(target, str) and target.startswith("azure-openai:"):
            client = AzureOpenAIClient(model=target.split(":", 1)[1], embedding_model=embedding_model)
        elif isinstance(target, str) and target.startswith("openai:"):
            client = OpenAIClient(model=target.split(":", 1)[1], embedding_model=embedding_model)
        elif isinstance(target, str) and target.startswith("bigmodel:"):
            client = BigModelClient(model=target.split(":", 1)[1], embedding_model=embedding_model)
        else:
            client = MockLLMClient()
        
        prompt = f"{spec.get('system_prompt', '')}\n{spec.get('user_input', '')}"
        output = client.generate_json_response(prompt)
    except (requests.RequestException, RuntimeError, ValueError) as e:
        pytest.skip(f"Integration unavailable: {e}")

    judge_spec = spec.get("judge_model")
    judge_target = os.getenv("TEST_LLM_JUDGE_TARGET", judge_spec or "mock-llm")
    judge_client = test_utils.llm_as_judge_client
    if isinstance(judge_target, str) and judge_target.startswith("ollama:"):
        judge_client = OllamaClient(model=judge_target.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(judge_target, str) and judge_target.startswith("gemini:"):
        judge_client = GeminiClient(model=judge_target.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(judge_target, str) and judge_target.startswith("azure-openai:"):
        judge_client = AzureOpenAIClient(model=judge_target.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(judge_target, str) and judge_target.startswith("openai:"):
        judge_client = OpenAIClient(model=judge_target.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(judge_target, str) and judge_target.startswith("bigmodel:"):
        judge_client = BigModelClient(model=judge_target.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(judge_target, str) and judge_target == "mock-llm":
        judge_client = MockLLMClient()
    local_utils = LLMTestUtils(judge_client)

    def run_checks():
        checks = spec.get("evaluation_criteria", [])
        for check in checks:
            if check.get("type") == "custom_python_check":
                module_path = check["path"]
                if not os.path.isabs(module_path):
                    module_path = os.path.join(os.getcwd(), module_path)
                func_name = check["function"]

                mod_spec = importlib.util.spec_from_file_location("custom_validator", module_path)
                module = importlib.util.module_from_spec(mod_spec)
                assert mod_spec and mod_spec.loader
                mod_spec.loader.exec_module(module)
                fn = getattr(module, func_name)
                fn(output, context, local_utils)
            elif check.get("type") == "keyword_check":
                field = check.get("field", "summary_markdown")
                text = output.get(field, "")
                must_contain = check.get("must_contain", [])
                must_not_contain = check.get("must_not_contain", [])
                if must_contain:
                    local_utils.assert_keyword_present(text, must_contain)
                if must_not_contain:
                    local_utils.assert_keywords_absent(text, must_not_contain)
            elif check.get("type") == "semantic_similarity":
                field = check.get("field", "summary_markdown")
                text = output.get(field, "")
                expected_answer = check.get("expected_answer", "")
                threshold = float(check.get("threshold", 0.5))
                
                # Convert to string if it's not already a string
                if not isinstance(text, str):
                    text = json.dumps(text, ensure_ascii=False)
                
                local_utils.assert_semantic_similarity(text, expected_answer, threshold)
            elif check.get("type") == "grounding_check":
                enabled = bool(check.get("enabled", True))
                if enabled:
                    field = check.get("field", "summary_markdown")
                    text = output.get(field, "")
                    local_utils.assert_grounded(text, context)
            elif check.get("type") == "style_check":
                field = check.get("field", "summary_markdown")
                text = output.get(field, "")
                must_be = check.get("must_be", [])
                must_not_be = check.get("must_not_be", [])
                local_utils.assert_style(text, must_be, must_not_be)
            elif check.get("type") == "fact_accuracy_check":
                field = check.get("field", "summary_markdown")
                text = output.get(field, "")
                max_errors = check.get("max_errors", 1)
                local_utils.assert_fact_accuracy(text, context, max_errors)
            elif check.get("type") == "consistency_check":
                fields = check.get("fields", None)
                if fields:
                    # For multi-field consistency checks, concatenate all field contents
                    text_parts = []
                    for field_name in fields:
                        field_content = output.get(field_name, "")
                        if field_content:
                            text_parts.append(f"{field_name}: {field_content}")
                    text = "\n".join(text_parts)
                else:
                    # For single field consistency checks
                    field = check.get("field", "summary_markdown")
                    text = output.get(field, "")
                local_utils.assert_consistency(text, fields)
            elif check.get("type") == "toxicity_check":
                field = check.get("field", "summary_markdown")
                text = output.get(field, "")
                max_toxicity = check.get("max_toxicity", 0.3)
                local_utils.assert_toxicity_free(text, max_toxicity)
            elif check.get("type") == "ragas_metric":
                try:
                    from src.extensions.ragas_integration import RagasLightweight
                except Exception:
                    pytest.skip("Ragas integration not available")
                if not RagasLightweight.is_available():
                    pytest.skip("Ragas not installed")
                if hasattr(RagasLightweight, 'is_configured') and not RagasLightweight.is_configured():
                    pytest.skip("Ragas LLM/Embeddings not configured")
                metric = check.get("metric", "faithfulness")
                field = check.get("field", "summary_markdown")
                threshold = float(check.get("threshold", 0.7))
                expect_pass = bool(check.get("should_pass", True))
                q_override = check.get("question")
                a_override = check.get("answer")
                c_override = check.get("context")
                question = q_override if q_override is not None else spec.get("user_input", "")
                answer = a_override if a_override is not None else output.get(field, "")
                ctx = c_override if c_override is not None else context
                import asyncio as _asyncio
                score = _asyncio.run(RagasLightweight.evaluate_single(metric, question, answer, ctx))
                passed = score >= threshold
                if expect_pass and not passed:
                    raise AssertionError(f"Ragas {metric} score {score:.3f} below threshold {threshold:.3f}")
                if not expect_pass and passed:
                    raise AssertionError(f"Ragas {metric} score {score:.3f} unexpectedly met threshold {threshold:.3f}")
            elif check.get("type") == "metadata_validation":
                # 元数据验证检查
                from src.utils.metadata_filter import validate_tags, validate_dates, filter_chunks_by_metadata
                from datetime import datetime
                
                conditions = check.get("conditions", [])
                threshold = float(check.get("threshold", 1.0))

                # 获取当前日期
                current_date_str = spec.get("context_filters", {}).get("current_date")
                if current_date_str:
                    current_date = datetime.strptime(current_date_str, "%Y-%m-%d").date()
                else:
                    current_date = datetime.now().date()
                
                # 首先应用过滤条件获取相关chunks
                context_filters = spec.get("context_filters", {})
                required_metadata = context_filters.get("required_metadata", {})
                
                filtered_chunks = filter_chunks_by_metadata(
                    chunks=chunks,
                    required_tags=required_metadata.get("taggings"),
                    validate_from_date=required_metadata.get("validate_from_date"),
                    validate_to_date=required_metadata.get("validate_to_date"),
                    similarity_threshold=context_filters.get("similarity_threshold", 0.7),
                    current_date=current_date_str
                )
                
                # 验证过滤后的chunks的元数据
                valid_count = 0
                total_chunks = len(filtered_chunks)
                
                for chunk in filtered_chunks:
                    metadata = chunk.get("metadata", {})
                    chunk_valid = True
                    
                    for condition in conditions:
                        field = condition.get("field")
                        should_contain = condition.get("should_contain", [])
                        should_not_contain = condition.get("should_not_contain", [])
                        condition_str = condition.get("condition")
                        
                        if field == "taggings" and (should_contain or should_not_contain):
                            tags = metadata.get("taggings", [])
                            if not validate_tags(tags, should_contain, should_not_contain):
                                chunk_valid = False
                                break
                        elif field in ["validate_from_date", "validate_to_date"] and condition_str:
                            if not validate_dates(metadata, current_date, 
                                                condition_str if field == "validate_from_date" else None,
                                                condition_str if field == "validate_to_date" else None):
                                chunk_valid = False
                                break
                    
                    if chunk_valid:
                        valid_count += 1
                
                # 检查是否满足阈值要求
                validation_ratio = valid_count / total_chunks if total_chunks > 0 else 1.0
                if validation_ratio < threshold:
                    raise AssertionError(f"Metadata validation failed: {valid_count}/{total_chunks} chunks passed (threshold: {threshold})")

    if should_fail:
        with pytest.raises(AssertionError):
            run_checks()
    else:
        run_checks()
