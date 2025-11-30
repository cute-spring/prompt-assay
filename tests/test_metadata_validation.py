"""
元数据验证测试套件
测试基于元数据（有效期、标签、相关性）的chunk过滤功能
"""

import pytest
import json
import os
from datetime import datetime, timedelta
from src.utils.metadata_filter import (
    filter_chunks_by_metadata,
    validate_metadata_completeness,
    sort_chunks_by_priority
)


@pytest.fixture
def test_chunks():
    """加载测试数据"""
    test_data_path = os.path.join(os.path.dirname(__file__), '..', 'test_data', 'metadata_enriched_chunks.json')
    with open(test_data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['chunks']


def test_financial_metadata_filtering(test_chunks):
    """测试金融信息的元数据过滤"""
    current_date = "2024-08-15"  # 在第三季度内
    
    filtered_chunks = filter_chunks_by_metadata(
        chunks=test_chunks,
        required_tags=["banking", "deposit", "current"],
        validate_from_date="<= current_date",
        validate_to_date=">= current_date",
        similarity_threshold=0.7,
        current_date=current_date
    )
    
    # 应该只返回finance_001（当前有效的利率信息）
    assert len(filtered_chunks) == 1
    assert filtered_chunks[0]['id'] == 'finance_001'
    
    # 验证内容包含正确的利率信息
    content = filtered_chunks[0]['content']
    assert "2.5%" in content  # 1年期利率
    assert "2024" in content  # 当前年份
    assert "第三季度" in content  # 当前季度


def test_medical_current_guidelines(test_chunks):
    """测试医疗指南的时效性过滤"""
    current_date = "2024-08-15"
    
    filtered_chunks = filter_chunks_by_metadata(
        chunks=test_chunks,
        required_tags=["healthcare", "treatment", "current"],
        validate_to_date=">= current_date",
        current_date=current_date
    )
    
    # 应该返回healthcare_001（当前有效的诊疗指南）
    assert len(filtered_chunks) >= 1
    
    healthcare_chunks = [chunk for chunk in filtered_chunks if chunk['id'] == 'healthcare_001']
    assert len(healthcare_chunks) == 1
    
    # 验证指南版本
    metadata = healthcare_chunks[0]['metadata']
    assert "2024" in metadata.get('version', '')


def test_exclude_deprecated_information(test_chunks):
    """测试排除过期信息"""
    current_date = "2024-08-15"
    
    filtered_chunks = filter_chunks_by_metadata(
        chunks=test_chunks,
        excluded_tags=["deprecated"],
        validate_to_date=">= current_date",
        current_date=current_date
    )
    
    # 不应该包含过期的finance_002
    finance_002_chunks = [chunk for chunk in filtered_chunks if chunk['id'] == 'finance_002']
    assert len(finance_002_chunks) == 0
    
    # 应该包含当前有效的信息
    current_chunks = [chunk for chunk in filtered_chunks 
                     if 'current' in chunk['metadata'].get('taggings', [])]
    assert len(current_chunks) > 0


def test_threshold_filtering(test_chunks):
    """测试相关性阈值过滤"""
    
    # 使用一个有效的当前日期，确保chunks不会因为过期而被过滤
    current_date = "2024-08-15"
    
    # 宽松阈值 (0.6)
    loose_filtered = filter_chunks_by_metadata(
        chunks=test_chunks,
        similarity_threshold=0.6,
        current_date=current_date
    )
    
    # 严格阈值 (0.75)
    strict_filtered = filter_chunks_by_metadata(
        chunks=test_chunks,
        similarity_threshold=0.75,
        current_date=current_date
    )
    
    # 验证宽松阈值返回更多结果
    assert len(loose_filtered) > len(strict_filtered)
    
    # 验证具体过滤结果
    # 宽松阈值应该包含所有score >= 0.6的chunks
    # 严格阈值应该只包含score >= 0.75的chunks
    assert len(loose_filtered) >= 6  # 大多数chunks分数在0.6以上
    assert len(strict_filtered) >= 3  # 几个chunks分数在0.75以上
    
    # 验证所有返回的chunk都满足阈值
    for chunk in strict_filtered:
        assert chunk['score'] >= 0.75


def test_metadata_completeness(test_chunks):
    """测试元数据完整性"""
    required_fields = ['title', 'taggings', 'validate_from_date', 'validate_to_date']
    
    completeness = validate_metadata_completeness(test_chunks, required_fields)
    
    # 应该具有高完整度
    assert completeness >= 0.8  # 80%的chunk具有完整元数据


def test_priority_sorting(test_chunks):
    """测试优先级排序"""
    # 为测试数据添加优先级信息
    for chunk in test_chunks:
        if 'metadata' not in chunk:
            chunk['metadata'] = {}
        
        # 设置不同的优先级
        if chunk['id'] == 'finance_001':
            chunk['metadata']['priority'] = 'high'
        elif chunk['id'] == 'healthcare_001':
            chunk['metadata']['priority'] = 'critical'
        else:
            chunk['metadata']['priority'] = 'medium'
    
    sorted_chunks = sort_chunks_by_priority(test_chunks)
    
    # 优先级最高的应该排在前面
    assert sorted_chunks[0]['metadata']['priority'] in ['critical', 'high']


def test_tag_validation_logic():
    """测试标签验证逻辑"""
    from src.utils.metadata_filter import validate_tags
    
    # 测试必须包含标签
    assert validate_tags(['banking', 'current'], ['banking'], None) == True
    assert validate_tags(['banking', 'current'], ['investment'], None) == False
    
    # 测试排除标签
    assert validate_tags(['banking', 'current'], None, ['deprecated']) == True
    assert validate_tags(['banking', 'deprecated'], None, ['deprecated']) == False
    
    # 测试组合条件
    assert validate_tags(['banking', 'current'], ['banking'], ['deprecated']) == True
    assert validate_tags(['banking', 'deprecated'], ['banking'], ['deprecated']) == False


if __name__ == "__main__":
    # 直接运行测试
    pytest.main([__file__, "-v"])