import pytest
import os

from src.framework.utils import MockLLMClient, TestUtils, OllamaClient


@pytest.fixture(scope="session")
def llm_judge_client():
    # Use mock client by default, but switch to real Ollama if available
    try:
        # Check if Ollama is available
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        response.raise_for_status()
        
        # Use nomic-embed-text for embeddings since qwen3:0.6b doesn't support embeddings
        return OllamaClient(model="qwen3:0.6b", embedding_model="nomic-embed-text:latest")
    except (requests.RequestException, ImportError):
        return MockLLMClient()


@pytest.fixture(scope="session")
def test_utils(llm_judge_client):
    return TestUtils(llm_judge_client)

