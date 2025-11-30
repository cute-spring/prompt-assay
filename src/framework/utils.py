from typing import Any, Dict, List
import re
import json
import requests
import os
import base64
from abc import ABC, abstractmethod
genai = None
AzureOpenAI = None
openai = None

class LLMClient(ABC):
    @abstractmethod
    def generate_json_response(self, prompt: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    def ask_binary_question(self, question: str, reference: str) -> bool:
        pass

    @abstractmethod
    def embed(self, text: str) -> List[float]:
        pass


class OllamaClient(LLMClient):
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


class AzureOpenAIClient(LLMClient):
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


class OpenAIClient(LLMClient):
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


class GeminiClient(LLMClient):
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


class BigModelClient(LLMClient):
    def __init__(self, model: str, embedding_model: str | None = None, 
                 api_key: str | None = None, 
                 base_url: str = "https://open.bigmodel.cn/api/paas/v4") -> None:
        """
        智谱AI（BigModel）客户端
        
        Args:
            model: 模型名称，如"glm-4"
            embedding_model: 嵌入模型名称（可选）
            api_key: 智谱API Key
            base_url: API基础URL
        """
        self.model = model
        self.embedding_model = embedding_model
        self.api_key = api_key or os.getenv("BIGMODEL_API_KEY")
        self.base_url = base_url.rstrip("/")
        
        if not self.api_key:
            raise ValueError("BigModel API key is required")

    def generate_json_response(self, prompt: str) -> Dict[str, Any]:
        """生成JSON格式的LLM响应"""
        url = f"{self.base_url}/chat/completions"
        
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
            "temperature": 0.1,
            "max_tokens": 204800,
            "response_format": {"type": "json_object"}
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
            raise RuntimeError(f"BigModel API请求失败: {e}")

    def ask_binary_question(self, question: str, reference: str) -> bool:
        """回答二元问题（是/否）"""
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        prompt = f"""请严格回答"是"或"否"。

问题: {question}
参考: {reference}

回答:"""
        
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
            raise RuntimeError(f"BigModel API请求失败: {e}")

    def embed(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
        if not self.embedding_model:
            raise ValueError("Embedding model is required for BigModel embeddings")
        
        url = f"{self.base_url}/embeddings"
        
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
            raise RuntimeError(f"BigModel Embedding API请求失败: {e}")


 
