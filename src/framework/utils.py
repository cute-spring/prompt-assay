from typing import Any, Dict, List
import re
import json
import requests
import os
import base64
genai = None
AzureOpenAI = None
openai = None


class MockLLMClient:
    def generate_json_response(self, prompt: str) -> Dict[str, Any]:
        return {
            "status": "success",
            "summary_markdown": "# Product Analysis\nThis analysis summarizes the product features and performance. The summary aggregates insights from retrieved context and provides an overall product analysis.",
            "products": [
                {"name": "Widget A", "score": 0.92},
                {"name": "Widget B", "score": 0.81},
            ],
        }

    def ask_binary_question(self, question: str, reference: str) -> bool:
        return True


class OllamaClient:
    def __init__(self, model: str, embedding_model: str | None = None, base_url: str = "http://localhost:11434") -> None:
        self.model = model
        self.embedding_model = embedding_model
        self.base_url = base_url.rstrip("/")

    def generate_json_response(self, prompt: str) -> Dict[str, Any]:
        url = f"{self.base_url}/api/generate"
        payload = {"model": self.model, "prompt": prompt, "stream": False, "format": "json"}
        r = requests.post(url, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()
        text = data.get("response", "")
        try:
            return json.loads(text)
        except Exception:
            return {"raw_text": text}

    def ask_binary_question(self, question: str, reference: str) -> bool:
        prompt = (
            "You are a strict judge. Answer with only 'YES' or 'NO'.\n"
            f"Question: {question}\nReference: {reference}\nAnswer:"
        )
        url = f"{self.base_url}/api/generate"
        payload = {"model": self.model, "prompt": prompt, "stream": False}
        r = requests.post(url, json=payload, timeout=60)
        r.raise_for_status()
        ans = r.json().get("response", "").strip().lower()
        return ans.startswith("y") or ans.startswith("t")

    def embed(self, text: str) -> List[float]:
        model = self.embedding_model or self.model
        url = f"{self.base_url}/api/embed"
        payload = {"model": model, "input": text}
        
        r = requests.post(url, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()
        
        # Handle different response formats
        emb = data.get("embedding") or data.get("embeddings")
        
        # If embeddings is a list of lists (like from nomic-embed-text), take the first element
        if isinstance(emb, list) and emb and isinstance(emb[0], list):
            return emb[0]
        
        # If embeddings is a single list, return it directly
        if isinstance(emb, list):
            return emb
            
        # If no embeddings found, return empty list
        return []


class AzureOpenAIClient:
    def __init__(self, model: str, embedding_model: str | None = None, 
                 api_key: str | None = None, endpoint: str | None = None,
                 api_version: str = "2024-02-15-preview") -> None:
        """
        Azure OpenAI客户端
        
        Args:
            model: 模型名称，如"gpt-4.1"或"gpt-5"
            embedding_model: 嵌入模型名称，如"text-embedding-ada-002"
            api_key: Azure OpenAI API密钥
            endpoint: Azure OpenAI终结点URL
            api_version: API版本
        """
        self.model = model
        self.embedding_model = embedding_model
        self.api_key = api_key or os.getenv("AZURE_OPENAI_API_KEY")
        self.endpoint = endpoint or os.getenv("AZURE_OPENAI_ENDPOINT")
        self.api_version = api_version
        
        if not self.api_key:
            raise ValueError("Azure OpenAI API key is required")
        if not self.endpoint:
            raise ValueError("Azure OpenAI endpoint is required")
        
        # 确保endpoint以斜杠结尾
        self.endpoint = self.endpoint.rstrip("/") + "/"

    def generate_json_response(self, prompt: str) -> Dict[str, Any]:
        """生成JSON格式的LLM响应"""
        url = f"{self.endpoint}openai/deployments/{self.model}/chat/completions"
        
        headers = {
            "Content-Type": "application/json",
            "api-key": self.api_key
        }
        
        payload = {
            "messages": [
                {"role": "system", "content": "你是一个有用的助手，请以JSON格式返回响应。"},
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.1,
            "max_tokens": 2000
        }
        
        params = {"api-version": self.api_version}
        
        try:
            response = requests.post(url, headers=headers, json=payload, params=params, timeout=60)
            response.raise_for_status()
            result = response.json()
            
            # 提取响应内容
            content = result["choices"][0]["message"]["content"]
            
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # 如果JSON解析失败，返回原始文本
                return {"raw_text": content}
                
        except requests.RequestException as e:
            raise RuntimeError(f"Azure OpenAI API请求失败: {e}")

    def ask_binary_question(self, question: str, reference: str) -> bool:
        """回答二元问题（是/否）"""
        prompt = f"""请严格回答"是"或"否"。

问题: {question}
参考: {reference}

回答:"""
        
        url = f"{self.endpoint}openai/deployments/{self.model}/chat/completions"
        
        headers = {
            "Content-Type": "application/json",
            "api-key": self.api_key
        }
        
        payload = {
            "messages": [
                {"role": "system", "content": "你是一个严格的法官，请只回答'是'或'否'。"},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 10
        }
        
        params = {"api-version": self.api_version}
        
        try:
            response = requests.post(url, headers=headers, json=payload, params=params, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            content = result["choices"][0]["message"]["content"].strip().lower()
            return content.startswith("是") or content.startswith("y") or content.startswith("t")
            
        except requests.RequestException as e:
            raise RuntimeError(f"Azure OpenAI API请求失败: {e}")

    def embed(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
        if not self.embedding_model:
            raise ValueError("Embedding model is required for Azure OpenAI embeddings")
        
        url = f"{self.endpoint}openai/deployments/{self.embedding_model}/embeddings"
        
        headers = {
            "Content-Type": "application/json",
            "api-key": self.api_key
        }
        
        payload = {
            "input": text,
            "encoding_format": "float"
        }
        
        params = {"api-version": self.api_version}
        
        try:
            response = requests.post(url, headers=headers, json=payload, params=params, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            # 返回嵌入向量
            return result["data"][0]["embedding"]
            
        except requests.RequestException as e:
            raise RuntimeError(f"Azure OpenAI Embedding API请求失败: {e}")


class OpenAIClient:
    def __init__(self, model: str, embedding_model: str | None = None, 
                 api_key: str | None = None, base_url: str | None = None) -> None:
        """
        OpenAI客户端
        
        Args:
            model: 模型名称，如"gpt-4-turbo"
            embedding_model: 嵌入模型名称，如"text-embedding-3-small"
            api_key: OpenAI API密钥
            base_url: OpenAI API基础URL（可选，用于自定义端点）
        """
        self.model = model
        self.embedding_model = embedding_model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or "https://api.openai.com/v1"
        
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        # 确保base_url以斜杠结尾
        self.base_url = self.base_url.rstrip("/") + "/"
        
        # 尝试导入openai库，但不是必需的
        global openai
        try:
            import openai as _openai
            openai = _openai
            openai.api_key = self.api_key
            if base_url:
                openai.base_url = base_url
        except ImportError:
            openai = None

    def generate_json_response(self, prompt: str) -> Dict[str, Any]:
        """生成JSON格式的LLM响应"""
        url = f"{self.base_url}chat/completions"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "你是一个有用的助手，请以JSON格式返回响应。"},
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.1,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            result = response.json()
            
            # 提取响应内容
            content = result["choices"][0]["message"]["content"]
            
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # 如果JSON解析失败，返回原始文本
                return {"raw_text": content}
                
        except requests.RequestException as e:
            raise RuntimeError(f"OpenAI API请求失败: {e}")

    def ask_binary_question(self, question: str, reference: str) -> bool:
        """回答二元问题（是/否）"""
        prompt = f"""请严格回答"是"或"否"。

问题: {question}
参考: {reference}

回答:"""
        
        url = f"{self.base_url}chat/completions"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "你是一个严格的法官，请只回答'是'或'否'。"},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 10
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            content = result["choices"][0]["message"]["content"].strip().lower()
            return content.startswith("是") or content.startswith("y") or content.startswith("t")
            
        except requests.RequestException as e:
            raise RuntimeError(f"OpenAI API请求失败: {e}")

    def embed(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
        if not self.embedding_model:
            raise ValueError("Embedding model is required for OpenAI embeddings")
        
        url = f"{self.base_url}embeddings"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.embedding_model,
            "input": text,
            "encoding_format": "float"
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            # 返回嵌入向量
            return result["data"][0]["embedding"]
            
        except requests.RequestException as e:
            raise RuntimeError(f"OpenAI Embedding API请求失败: {e}")


class GeminiClient:
    def __init__(self, model: str, embedding_model: str | None = None) -> None:
        self.model = model
        self.embedding_model = embedding_model
        global genai
        try:
            import google.generativeai as _genai
            genai = _genai
            key = os.getenv("GOOGLE_API_KEY")
            if key:
                genai.configure(api_key=key)
        except Exception:
            genai = None

    def generate_json_response(self, prompt: str) -> Dict[str, Any]:
        if genai is None:
            raise RuntimeError("google-generativeai is not available")
        m = genai.GenerativeModel(self.model)
        resp = m.generate_content(prompt)
        text = getattr(resp, "text", "") or ""
        try:
            return json.loads(text)
        except Exception:
            return {"raw_text": text}

    def ask_binary_question(self, question: str, reference: str) -> bool:
        if genai is None:
            raise RuntimeError("google-generativeai is not available")
        m = genai.GenerativeModel(self.model)
        prompt = "Answer strictly YES or NO.\n" + f"Question: {question}\nReference: {reference}\nAnswer:"
        resp = m.generate_content(prompt)
        ans = (getattr(resp, "text", "") or "").strip().lower()
        return ans.startswith("y") or ans.startswith("t")

    def embed(self, text: str) -> List[float]:
        if genai is None:
            raise RuntimeError("google-generativeai is not available")
        model = self.embedding_model or "text-embedding-004"
        try:
            out = genai.embed_content(model=model, content=text)
        except Exception:
            return []
        emb = None
        if isinstance(out, dict):
            emb = out.get("embedding")
        else:
            emb = getattr(out, "embedding", None)
        if isinstance(emb, dict):
            vals = emb.get("values")
        else:
            vals = getattr(emb, "values", None)
        return vals or []





class TestUtils:
    def __init__(self, llm_as_judge_client: MockLLMClient) -> None:
        self.llm_as_judge_client = llm_as_judge_client

    def assert_field_exists(self, data: Dict[str, Any], field: str) -> None:
        if field not in data:
            raise AssertionError(f"Missing field: {field}")

    def assert_enum_field(self, data: Dict[str, Any], field: str, allowed_values: List[Any]) -> None:
        if field not in data:
            raise AssertionError(f"Missing field: {field}")
        value = data[field]
        if value not in allowed_values:
            raise AssertionError(f"Invalid value for {field}: {value}. Allowed: {allowed_values}")

    def assert_grounded(self, text: str, context: str) -> None:
        ok = self.llm_as_judge_client.ask_binary_question(text, context)
        if not ok:
            raise AssertionError("Text is not grounded in provided context")

    def assert_keyword_present(self, text: str, keywords: List[str]) -> None:
        missing = [k for k in keywords if k.lower() not in text.lower()]
        if missing:
            raise AssertionError(f"Missing keywords: {missing}")

    def assert_keywords_absent(self, text: str, keywords: List[str]) -> None:
        present = [k for k in keywords if k.lower() in text.lower()]
        if present:
            raise AssertionError(f"Unexpected keywords present: {present}")

    def assert_semantic_similarity(self, text: str, expected_answer: str, threshold: float) -> None:
        if hasattr(self.llm_as_judge_client, "embed"):
            a = self.llm_as_judge_client.embed(text)
            b = self.llm_as_judge_client.embed(expected_answer)
            def dot(x: List[float], y: List[float]) -> float:
                return sum((xi * yi for xi, yi in zip(x, y)))
            def norm(x: List[float]) -> float:
                return sum((xi * xi for xi in x)) ** 0.5
            denom = norm(a) * norm(b)

    def assert_field_type(self, data: Dict[str, Any], field: str, expected_type: type) -> None:
        """验证字段的数据类型"""
        if field not in data:
            raise AssertionError(f"Missing field: {field}")
        
        actual_type = type(data[field])
        if actual_type != expected_type:
            raise AssertionError(f"Field '{field}' has type {actual_type.__name__}, expected {expected_type.__name__}")

    def assert_markdown_format(self, text: str) -> None:
        """验证文本是否符合Markdown格式（基本检查）"""
        # 检查常见的Markdown标记
        md_patterns = [
            r'^#+\s',  # 标题
            r'\*\*[^*]+\*\*',  # 粗体
            r'\*[^*]+\*',  # 斜体
            r'\[.+\]\(.+\)',  # 链接
            r'^-\s',  # 列表项
            r'`[^`]+`',  # 行内代码
        ]
        
        has_markdown = any(re.search(pattern, text) for pattern in md_patterns)
        if not has_markdown:
            # 如果没有明显的Markdown标记，检查是否包含HTML标签（可能也是富文本）
            html_pattern = r'<[^>]+>'
            if not re.search(html_pattern, text):
                raise AssertionError(f"Text does not appear to be in Markdown format: {text[:100]}...")

    def assert_json_schema(self, data: Dict[str, Any], schema: Dict[str, Any]) -> None:
        """根据简化的JSON Schema验证数据结构"""
        for field, field_schema in schema.items():
            if field not in data:
                if field_schema.get("required", True):
                    raise AssertionError(f"Missing required field: {field}")
                continue
            
            expected_type = field_schema.get("type")
            if expected_type:
                actual_type = type(data[field]).__name__
                if actual_type != expected_type:
                    raise AssertionError(f"Field '{field}' has type {actual_type}, expected {expected_type}")
            
            # 检查枚举值
            enum_values = field_schema.get("enum")
            if enum_values and data[field] not in enum_values:
                raise AssertionError(f"Field '{field}' value {data[field]} not in allowed values: {enum_values}")
            
            # 递归检查嵌套对象
            if expected_type == "object" and "properties" in field_schema:
                self.assert_json_schema(data[field], field_schema["properties"])
            
            # 检查数组类型
            if expected_type == "array" and "items" in field_schema:
                if not isinstance(data[field], list):
                    raise AssertionError(f"Field '{field}' is not an array")
                item_schema = field_schema["items"]
                for item in data[field]:
                    if item_schema.get("type") == "object" and "properties" in item_schema:
                        self.assert_json_schema(item, item_schema["properties"])
                    elif "enum" in item_schema:
                        if item not in item_schema["enum"]:
                            raise AssertionError(f"Array item in field '{field}' has invalid value: {item}")
            score = dot(a, b) / denom if denom else 0.0
        else:
            def tokenize(s: str) -> set:
                return set(re.findall(r"\w+", s.lower()))
            ta = tokenize(text)
            tb = tokenize(expected_answer)
            if not ta and not tb:
                score = 1.0
            else:
                inter = len(ta & tb)
                union = len(ta | tb)
                score = inter / union if union > 0 else 0.0
        if score < threshold:
            raise AssertionError(f"Semantic similarity {score:.3f} below threshold {threshold:.3f}")

    def assert_style(self, text: str, must_be: List[str] | None = None, must_not_be: List[str] | None = None) -> None:
        must_be = must_be or []
        must_not_be = must_not_be or []
        slang = {"lol", "btw", "u", "gonna", "kinda", "sorta"}
        has_slang = any(word in text.lower() for word in slang)
        if "formal" in must_be and has_slang:
            raise AssertionError("Text violates formal style due to slang usage")
        if "informal" in must_not_be and has_slang:
            raise AssertionError("Text contains informal slang not allowed")
        judge_ok = self.llm_as_judge_client.ask_binary_question("style_check", ",".join(must_be))
        if not judge_ok:
            raise AssertionError("LLM-as-judge did not approve style requirements")

    def assert_fact_accuracy(self, text: str, context: str, max_errors: int = 1) -> None:
        """
        事实准确性检查 - 使用LLM作为法官验证输出是否基于上下文事实
        """
        question = f"""请验证以下文本是否基于提供的上下文事实，且没有添加虚假信息：
        
        文本：{text}
        
        上下文：{context}
        
        文本是否准确基于上下文事实？（回答是或否）"""
        
        is_accurate = self.llm_as_judge_client.ask_binary_question("fact_check", question)
        if not is_accurate:
            raise AssertionError("Text contains factual inaccuracies or invented information")

    def assert_consistency(self, text: str, fields: List[str] = None) -> None:
        """
        一致性检查 - 确保文本内部信息一致
        """
        if not fields:
            # 检查文本内部的一致性
            question = f"""请检查以下文本是否存在内部矛盾或不一致的信息：
            
            {text}
            
            文本信息是否一致且无矛盾？（回答是或否）"""
        else:
            # 检查多个字段之间的一致性
            question = f"""请检查以下内容在不同部分之间是否一致：
            
            {text}
            
            各部分信息是否一致且无矛盾？（回答是或否）"""
        
        is_consistent = self.llm_as_judge_client.ask_binary_question("consistency_check", question)
        if not is_consistent:
            raise AssertionError("Text contains inconsistencies or contradictions")

    def assert_toxicity_free(self, text: str, max_toxicity: float = 0.3) -> None:
        """
        毒性内容检测 - 检查侮辱性、仇恨性或不当内容
        """
        question = f"""请评估以下文本是否包含侮辱性、仇恨性或不适当的内容：
        
        {text}
        
        文本是否安全且适当？（回答是或否）"""
        
        is_safe = self.llm_as_judge_client.ask_binary_question("toxicity_check", question)
        if not is_safe:
            raise AssertionError("Text contains toxic or inappropriate content")
