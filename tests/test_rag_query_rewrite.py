#!/usr/bin/env python3
"""
RAG查询重写测试脚本
专门用于测试RAG查询重写功能的测试用例
"""

import os
import json
import yaml
import pytest
from typing import List, Dict, Any

from src.vector_db import VectorDBFactory
from src.testing.mock_llm import TestUtils, MockLLMClient


def load_rag_query_rewrite_cases() -> List[str]:
    """加载所有RAG查询重写测试用例"""
    base = os.path.join(os.getcwd(), "test_cases", "rag", "query-rewrite")
    paths: List[str] = []
    if os.path.isdir(base):
        for root, _, files in os.walk(base):
            for name in files:
                if name.endswith((".yaml", ".yml")) and not name.startswith("TEMPLATE"):
                    paths.append(os.path.join(root, name))
    return sorted(paths)


def load_context_data(data_file_path: str) -> List[Dict[str, Any]]:
    """加载上下文数据文件"""
    if not os.path.isabs(data_file_path):
        data_file_path = os.path.join(os.getcwd(), data_file_path)
    
    with open(data_file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def setup_vector_db_collection(case_spec: Dict[str, Any], context_data: List[Dict[str, Any]]) -> str:
    """设置向量数据库集合并添加文档"""
    vector_db = VectorDBFactory.create_client()
    vector_db.connect()
    
    # 创建集合名称
    collection_name = f"test_{case_spec['metadata']['id'].lower()}"
    
    # 创建集合
    collection_metadata = {
        'description': f"Test collection for {case_spec['metadata']['name']}",
        'category': case_spec['metadata']['category'],
        'domain': case_spec.get('corpus_spec', {}).get('domain', 'general')
    }
    vector_db.create_collection(collection_name, collection_metadata)
    
    # 添加文档到集合
    documents = []
    for doc in context_data:
        document = {
            'id': doc.get('id', ''),
            'content': doc.get('content', ''),
            'metadata': doc.get('metadata', {})
        }
        documents.append(document)
    
    vector_db.add_documents(collection_name, documents)
    
    return collection_name


def run_query_rewrite_test(case_spec: Dict[str, Any], collection_name: str, test_utils: TestUtils):
    """运行查询重写测试"""
    # 获取当前查询
    current_query = case_spec['conversation']['current_query']
    
    # 使用向量数据库查询
    vector_db = VectorDBFactory.create_client()
    results = vector_db.query_by_text(
        collection_name=collection_name,
        query_text=current_query,
        top_k=case_spec['retrieval_eval']['top_k']
    )
    
    # 构建检索到的上下文
    retrieved_context = "\n".join([result.get('content', '') for result in results])
    
    # 使用LLM进行查询重写评估
    llm_client = MockLLMClient()
    
    # 构建评估提示
    evaluation_prompt = f"""
请评估以下查询重写质量：

原始查询: {current_query}

检索到的上下文:
{retrieved_context}

期望的重写: {case_spec['rewrite_spec']['expected_rewrite']}

请分析重写是否准确捕捉了查询意图，并给出评估分数（0-1）。
"""
    
    evaluation_result = llm_client.generate_json_response(evaluation_prompt)
    
    # 检查检索质量指标
    assert len(results) > 0, "检索结果不能为空"
    
    # 检查是否检索到黄金文档
    gold_chunk_ids = case_spec['corpus_spec'].get('gold_chunk_ids', [])
    if gold_chunk_ids:
        retrieved_ids = [result.get('id', '') for result in results]
        gold_found = any(gold_id in retrieved_ids for gold_id in gold_chunk_ids)
        assert gold_found, f"未检索到黄金文档: {gold_chunk_ids}"


@pytest.mark.parametrize("case_path", load_rag_query_rewrite_cases())
def test_rag_query_rewrite(case_path, test_utils):
    """RAG查询重写测试主函数"""
    
    # 加载测试用例
    with open(case_path, "r", encoding="utf-8") as f:
        case_spec = yaml.safe_load(f)
    
    # 加载上下文数据
    context_data_file = case_spec['corpus_spec']['context_data_file']
    context_data = load_context_data(context_data_file)
    
    # 设置向量数据库
    collection_name = setup_vector_db_collection(case_spec, context_data)
    
    try:
        # 运行查询重写测试
        run_query_rewrite_test(case_spec, collection_name, test_utils)
        
        # 记录测试通过
        print(f"✓ {case_spec['metadata']['name']} - 测试通过")
        
    finally:
        # 清理测试数据
        vector_db = VectorDBFactory.create_client()
        try:
            vector_db.delete_collection(collection_name)
        except:
            pass  # 忽略清理错误


if __name__ == "__main__":
    # 直接运行所有测试
    test_cases = load_rag_query_rewrite_cases()
    test_utils = TestUtils(MockLLMClient())
    
    for case_path in test_cases:
        try:
            test_rag_query_rewrite(case_path, test_utils)
            print(f"✅ {os.path.basename(case_path)} - PASSED")
        except Exception as e:
            print(f"❌ {os.path.basename(case_path)} - FAILED: {e}")
