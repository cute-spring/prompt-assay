import os
import json
import importlib.util
from typing import List

import pytest
import yaml
import requests

from src.framework.utils import MockLLMClient, OllamaClient, GeminiClient, AzureOpenAIClient, OpenAIClient, TestUtils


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

    data_path = spec.get("context_data_file")
    if not os.path.isabs(data_path):
        data_path = os.path.join(os.getcwd(), data_path)

    with open(data_path, "r", encoding="utf-8") as cf:
        chunks = json.load(cf)

    context = "\n".join(str(chunk.get("content", "")) for chunk in chunks)

    # Global override: environment variable takes precedence over test case target_model
    target = os.getenv("TEST_LLM_TARGET", spec.get("target_model", "mock-llm"))
    embedding_model = spec.get("embedding_model")
    if isinstance(embedding_model, str) and ":" in embedding_model:
        # normalize provider-prefixed embedding model like "ollama:nomic-embed-text:latest"
        embedding_model = embedding_model.split(":", 1)[1]
    if isinstance(target, str) and target.startswith("ollama:"):
        client = OllamaClient(model=target.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(target, str) and target.startswith("gemini:"):
        client = GeminiClient(model=target.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(target, str) and target.startswith("azure-openai:"):
        client = AzureOpenAIClient(model=target.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(target, str) and target.startswith("openai:"):
        client = OpenAIClient(model=target.split(":", 1)[1], embedding_model=embedding_model)
    else:
        client = MockLLMClient()
    prompt = f"{spec.get('system_prompt', '')}\n{spec.get('user_input', '')}"
    try:
        output = client.generate_json_response(prompt)
    except (requests.RequestException, RuntimeError) as e:
        pytest.skip(f"Integration unavailable: {e}")

    judge_spec = spec.get("judge_model")
    judge_client = test_utils.llm_as_judge_client
    if isinstance(judge_spec, str) and judge_spec.startswith("ollama:"):
        judge_client = OllamaClient(model=judge_spec.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(judge_spec, str) and judge_spec.startswith("gemini:"):
        judge_client = GeminiClient(model=judge_spec.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(judge_spec, str) and judge_spec.startswith("azure-openai:"):
        judge_client = AzureOpenAIClient(model=judge_spec.split(":", 1)[1], embedding_model=embedding_model)
    elif isinstance(judge_spec, str) and judge_spec.startswith("openai:"):
        judge_client = OpenAIClient(model=judge_spec.split(":", 1)[1], embedding_model=embedding_model)
    local_utils = TestUtils(judge_client)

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
            
            # Debug: check the type of text being passed to semantic similarity
            print(f"DEBUG: Semantic similarity field '{field}' type: {type(text)}, value: {text}")
            
            # Convert to string if it's not already a string
            if not isinstance(text, str):
                text = json.dumps(text, ensure_ascii=False)
                print(f"DEBUG: Converted to string: {text}")
            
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
            field = check.get("field", "summary_markdown")
            text = output.get(field, "")
            fields = check.get("fields", None)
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
