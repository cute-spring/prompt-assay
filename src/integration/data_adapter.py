"""
数据适配器模块
将数据库中的用例数据转换为测试框架格式
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import logging
from ..utils.metadata_filter import validate_metadata_completeness

logger = logging.getLogger(__name__)


class TestDataAdapter:
    """测试数据适配器，负责数据格式转换和验证"""
    
    # 字段映射配置（数据库字段 -> 测试框架字段）
    FIELD_MAPPING = {
        # 基础字段映射
        'case_id': 'id',
        'content_text': 'content',
        'title': 'metadata.title',
        'tags': 'metadata.taggings',
        'valid_from': 'metadata.validate_from_date',
        'valid_to': 'metadata.validate_to_date',
        'category': 'metadata.category',
        'priority': 'metadata.priority',
        'relevance_score': 'score',
        'embedding_vector': 'embedding_text'
    }
    
    # 必需字段检查
    REQUIRED_FIELDS = ['id', 'content', 'metadata']
    
    @classmethod
    def adapt_single_case(cls, db_case: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        转换单个数据库用例为测试框架格式
        
        Args:
            db_case: 数据库中的用例数据
            
        Returns:
            转换后的测试用例，如果转换失败返回None
        """
        try:
            adapted_case = {}
            
            # 处理基础字段映射
            for db_field, framework_field in cls.FIELD_MAPPING.items():
                if db_field in db_case:
                    cls._set_nested_field(adapted_case, framework_field, db_case[db_field])
            
            # 确保必需字段存在
            if not all(field in adapted_case for field in cls.REQUIRED_FIELDS):
                logger.warning(f"用例缺失必需字段: {db_case.get('case_id', 'unknown')}")
                return None
            
            # 确保metadata字段存在
            if 'metadata' not in adapted_case:
                adapted_case['metadata'] = {}
            
            # 设置默认metadata字段
            metadata = adapted_case['metadata']
            metadata.setdefault('taggings', [])
            metadata.setdefault('validate_from_date', '2000-01-01')
            metadata.setdefault('validate_to_date', '2099-12-31')
            
            # 验证metadata完整性
            if not validate_metadata_completeness(adapted_case):
                logger.warning(f"用例metadata不完整: {adapted_case['id']}")
                return None
            
            return adapted_case
            
        except (KeyError, TypeError, ValueError) as e:
            logger.error(f"用例转换失败: {e}")
            return None
    
    @classmethod
    def adapt_batch_cases(cls, db_cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """批量转换用例数据"""
        adapted_cases = []
        
        for db_case in db_cases:
            adapted_case = cls.adapt_single_case(db_case)
            if adapted_case:
                adapted_cases.append(adapted_case)
        
        logger.info(f"成功转换 {len(adapted_cases)}/{len(db_cases)} 个用例")
        return adapted_cases
    
    @classmethod
    def _set_nested_field(cls, obj: Dict[str, Any], field_path: str, value: Any):
        """设置嵌套字段值"""
        if '.' in field_path:
            parts = field_path.split('.')
            current = obj
            for part in parts[:-1]:
                if part not in current:
                    current[part] = {}
                current = current[part]
            current[parts[-1]] = value
        else:
            obj[field_path] = value
    
    @classmethod
    def generate_test_chunks_file(cls, 
                                adapted_cases: List[Dict[str, Any]],
                                output_path: str):
        """
        生成测试chunks文件
        
        Args:
            adapted_cases: 转换后的用例列表
            output_path: 输出文件路径
        """
        test_data = {
            'chunks': adapted_cases,
            'metadata': {
                'source': 'database_api',
                'generated_date': datetime.now().isoformat(),
                'total_cases': len(adapted_cases),
                'description': '从数据库API自动生成的测试用例数据'
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(test_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"已生成测试文件: {output_path} ({len(adapted_cases)} 个用例)")


# 特定业务领域的适配器（可根据需要扩展）

class FinancialDataAdapter(TestDataAdapter):
    """金融数据专用适配器"""
    
    FIELD_MAPPING = {
        **TestDataAdapter.FIELD_MAPPING,
        'interest_rate': 'metadata.interest_rate',
        'effective_date': 'metadata.effective_date',
        'bank_name': 'metadata.bank_name',
        'product_type': 'metadata.product_type'
    }


class MedicalDataAdapter(TestDataAdapter):
    """医疗数据专用适配器"""
    
    FIELD_MAPPING = {
        **TestDataAdapter.FIELD_MAPPING,
        'disease_code': 'metadata.disease_code',
        'treatment_guideline': 'metadata.treatment_guideline',
        'authority': 'metadata.authority',
        'version': 'metadata.version'
    }