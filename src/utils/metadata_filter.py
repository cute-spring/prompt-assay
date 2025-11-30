"""
元数据过滤工具函数
提供基于有效期、标签、相关性阈值的chunk过滤功能
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def filter_chunks_by_metadata(
    chunks: List[Dict[str, Any]],
    required_tags: Optional[List[str]] = None,
    excluded_tags: Optional[List[str]] = None,
    validate_from_date: Optional[str] = None,
    validate_to_date: Optional[str] = None,
    similarity_threshold: float = 0.7,
    current_date: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    基于元数据过滤chunks
    
    Args:
        chunks: 包含元数据的chunk列表
        required_tags: 必须包含的标签列表
        excluded_tags: 必须排除的标签列表
        validate_from_date: 有效期开始日期条件
        validate_to_date: 有效期结束日期条件
        similarity_threshold: 相关性分数阈值
        current_date: 当前日期（默认为今天）
        
    Returns:
        过滤后的chunk列表
    """
    if not chunks:
        return []
    
    current_date_obj = datetime.now().date() if not current_date else datetime.strptime(current_date, '%Y-%m-%d').date()
    
    filtered_chunks = []
    
    for chunk in chunks:
        # 跳过没有元数据的chunk
        if 'metadata' not in chunk:
            continue
            
        metadata = chunk['metadata']
        
        # 1. 相关性分数过滤
        if 'score' in chunk and chunk['score'] < similarity_threshold:
            continue
            
        # 2. 标签过滤
        if not validate_tags(metadata.get('taggings', []), required_tags, excluded_tags):
            continue
            
        # 3. 有效期过滤
        if not validate_dates(metadata, current_date_obj, validate_from_date, validate_to_date):
            continue
            
        filtered_chunks.append(chunk)
    
    logger.info(f"过滤后剩余 {len(filtered_chunks)}/{len(chunks)} 个chunks")
    return filtered_chunks


def validate_tags(
    actual_tags: List[str],
    required_tags: Optional[List[str]] = None,
    excluded_tags: Optional[List[str]] = None
) -> bool:
    """验证标签是否符合要求"""
    # 必须包含所有required_tags
    if required_tags:
        if not all(tag in actual_tags for tag in required_tags):
            return False
    
    # 不能包含任何excluded_tags
    if excluded_tags:
        if any(tag in actual_tags for tag in excluded_tags):
            return False
            
    return True


def validate_dates(
    metadata: Dict[str, Any],
    current_date: datetime.date,
    validate_from_condition: Optional[str] = None,
    validate_to_condition: Optional[str] = None
) -> bool:
    """验证日期条件"""
    # 检查有效期字段是否存在
    from_date_str = metadata.get('validate_from_date')
    to_date_str = metadata.get('validate_to_date')
    
    if not from_date_str or not to_date_str:
        # 如果没有有效期信息，默认通过
        return True
    
    try:
        from_date = datetime.strptime(from_date_str, '%Y-%m-%d').date()
        to_date = datetime.strptime(to_date_str, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        # 日期格式错误，默认通过
        return True
    
    # 检查当前日期是否在有效期内
    if not (from_date <= current_date <= to_date):
        return False
    
    # 检查额外的日期条件
    if validate_from_condition and not eval_date_condition(from_date, validate_from_condition, current_date):
        return False
        
    if validate_to_condition and not eval_date_condition(to_date, validate_to_condition, current_date):
        return False
        
    return True


def eval_date_condition(date_obj: datetime.date, condition: str, current_date: datetime.date) -> bool:
    """评估日期条件表达式"""
    try:
        # 支持的条件格式: "<= current_date", ">= 2024-01-01", etc.
        condition = condition.replace('current_date', f'datetime({current_date.year}, {current_date.month}, {current_date.day}).date()')
        return eval(f"date_obj {condition}")
    except:
        return False


def sort_chunks_by_priority(chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """根据元数据优先级对chunks进行排序"""
    priority_map = {
        'critical': 0,
        'high': 1,
        'medium': 2,
        'low': 3,
        '': 4  # 无优先级信息
    }
    
    def get_priority(chunk):
        metadata = chunk.get('metadata', {})
        priority = metadata.get('priority', '')
        return priority_map.get(priority, 4)
    
    return sorted(chunks, key=get_priority)


def validate_metadata_completeness(chunks: List[Dict[str, Any]], required_fields: List[str]) -> float:
    """验证元数据完整性，返回完整度比例"""
    if not chunks:
        return 0.0
    
    complete_count = 0
    
    for chunk in chunks:
        metadata = chunk.get('metadata', {})
        if all(field in metadata and metadata[field] for field in required_fields):
            complete_count += 1
    
    return complete_count / len(chunks)


def extract_metadata_for_prompt(chunks: List[Dict[str, Any]]) -> str:
    """为提示词工程提取元数据信息"""
    prompt_sections = []
    
    for i, chunk in enumerate(chunks, 1):
        metadata = chunk.get('metadata', {})
        content = chunk.get('content', '')
        
        section = f"【信息片段 {i}】\n"
        section += f"标题：{metadata.get('title', '无标题')}\n"
        
        if 'validate_from_date' in metadata and 'validate_to_date' in metadata:
            section += f"有效期：{metadata['validate_from_date']} 至 {metadata['validate_to_date']}\n"
        
        if 'taggings' in metadata:
            section += f"标签：{', '.join(metadata['taggings'])}\n"
        
        section += f"\n内容：\n{content[:300]}..." if len(content) > 300 else f"\n内容：\n{content}"
        
        prompt_sections.append(section)
    
    return "\n\n".join(prompt_sections)