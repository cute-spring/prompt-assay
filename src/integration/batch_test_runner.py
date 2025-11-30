"""
批量测试执行器
从数据库获取用例并执行批量测试
"""

import asyncio
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

from .database_client import DatabaseAPIClient, create_database_client
from .data_adapter import TestDataAdapter
from ..utils.metadata_filter import filter_chunks_by_metadata

logger = logging.getLogger(__name__)


class BatchTestRunner:
    """批量测试运行器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化批量测试运行器
        
        Args:
            config: 配置字典，包含API连接信息和测试参数
        """
        self.config = config
        self.db_client = create_database_client(config)
        self.executor = ThreadPoolExecutor(
            max_workers=config.get('max_workers', 10)
        )
    
    def fetch_test_cases(self, 
                       query_params: Optional[Dict[str, Any]] = None,
                       limit: int = 100) -> List[Dict[str, Any]]:
        """从数据库获取测试用例"""
        logger.info(f"开始从数据库获取测试用例，限制: {limit}")
        
        try:
            # 检查API连接
            if not self.db_client.health_check():
                logger.error("数据库API服务不可用")
                return []
            
            # 获取用例数据
            db_cases = self.db_client.get_batch_test_cases(
                query_params=query_params,
                max_cases=limit
            )
            
            logger.info(f"成功获取 {len(db_cases)} 个数据库用例")
            return db_cases
            
        except Exception as e:
            logger.error(f"获取测试用例失败: {e}")
            return []
    
    def adapt_test_cases(self, db_cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """转换数据库用例为测试框架格式"""
        return TestDataAdapter.adapt_batch_cases(db_cases)
    
    def save_test_data(self, adapted_cases: List[Dict[str, Any]], 
                      output_dir: str = "test_data/generated"):
        """保存转换后的测试数据"""
        # 创建输出目录
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"batch_test_cases_{timestamp}.json"
        file_path = output_path / filename
        
        # 保存文件
        test_data = {
            'chunks': adapted_cases,
            'metadata': {
                'source': 'database_api_batch',
                'generated_date': datetime.now().isoformat(),
                'total_cases': len(adapted_cases),
                'query_params': self.config.get('query_params', {})
            }
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(test_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"测试数据已保存: {file_path}")
        return str(file_path)
    
    def run_single_test(self, test_case: Dict[str, Any], 
                      test_config: Dict[str, Any]) -> Dict[str, Any]:
        """执行单个测试用例"""
        try:
            # 应用元数据过滤
            filtered_chunks = filter_chunks_by_metadata(
                chunks=[test_case],
                **test_config.get('filter_params', {})
            )
            
            # 这里可以添加具体的测试逻辑
            # 例如：调用LLM API、验证结果等
            
            test_result = {
                'case_id': test_case.get('id'),
                'passed': len(filtered_chunks) > 0,
                'filtered_count': len(filtered_chunks),
                'score': test_case.get('score', 0),
                'timestamp': datetime.now().isoformat()
            }
            
            return test_result
            
        except Exception as e:
            logger.error(f"测试用例执行失败: {test_case.get('id')}, 错误: {e}")
            return {
                'case_id': test_case.get('id'),
                'passed': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def run_batch_tests(self, 
                       test_cases: List[Dict[str, Any]],
                       test_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """批量执行测试"""
        logger.info(f"开始批量执行 {len(test_cases)} 个测试用例")
        
        results = []
        
        # 使用线程池并行执行
        future_to_case = {
            self.executor.submit(self.run_single_test, case, test_config): case
            for case in test_cases
        }
        
        for future in as_completed(future_to_case):
            case = future_to_case[future]
            try:
                result = future.result()
                results.append(result)
                
                if result['passed']:
                    logger.debug(f"用例通过: {case.get('id')}")
                else:
                    logger.warning(f"用例失败: {case.get('id')}")
                    
            except Exception as e:
                logger.error(f"用例执行异常: {case.get('id')}, 错误: {e}")
                results.append({
                    'case_id': case.get('id'),
                    'passed': False,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
        
        return results
    
    def generate_test_report(self, 
                           results: List[Dict[str, Any]],
                           output_dir: str = "test_reports") -> str:
        """生成测试报告"""
        # 计算统计信息
        total_cases = len(results)
        passed_cases = sum(1 for r in results if r.get('passed', False))
        failed_cases = total_cases - passed_cases
        pass_rate = (passed_cases / total_cases * 100) if total_cases > 0 else 0
        
        # 创建报告
        report = {
            'summary': {
                'total_cases': total_cases,
                'passed_cases': passed_cases,
                'failed_cases': failed_cases,
                'pass_rate': round(pass_rate, 2),
                'execution_time': datetime.now().isoformat(),
                'test_config': self.config
            },
            'detailed_results': results,
            'failed_cases': [r for r in results if not r.get('passed', False)]
        }
        
        # 保存报告
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"batch_test_report_{timestamp}.json"
        report_path = output_path / report_filename
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        logger.info(
            f"测试报告生成完成: {passed_cases}/{total_cases} 通过 "
            f"(通过率: {pass_rate:.2f}%)"
        )
        
        return str(report_path)
    
    def run_complete_pipeline(self):
        """运行完整的测试管道"""
        logger.info("🚀 开始运行批量测试管道")
        
        # 1. 获取测试用例
        db_cases = self.fetch_test_cases(
            query_params=self.config.get('query_params'),
            limit=self.config.get('batch_size', 50)
        )
        
        if not db_cases:
            logger.error("未获取到测试用例，管道终止")
            return None
        
        # 2. 转换数据格式
        adapted_cases = self.adapt_test_cases(db_cases)
        
        if not adapted_cases:
            logger.error("数据转换失败，管道终止")
            return None
        
        # 3. 保存测试数据
        data_file = self.save_test_data(adapted_cases)
        
        # 4. 执行批量测试
        test_results = self.run_batch_tests(
            adapted_cases,
            self.config.get('test_config', {})
        )
        
        # 5. 生成测试报告
        report_file = self.generate_test_report(test_results)
        
        logger.info(f"✅ 批量测试管道完成")
        logger.info(f"   数据文件: {data_file}")
        logger.info(f"   报告文件: {report_file}")
        
        return {
            'data_file': data_file,
            'report_file': report_file,
            'total_cases': len(adapted_cases),
            'passed_cases': sum(1 for r in test_results if r.get('passed', False))
        }
    
    def close(self):
        """清理资源"""
        self.executor.shutdown()


# 工具函数
def load_config(config_path: str = "config/batch_test_config.yaml") -> Dict[str, Any]:
    """加载配置文件"""
    import yaml
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logger.warning(f"配置文件不存在: {config_path}")
        return {}


def create_default_config() -> Dict[str, Any]:
    """创建默认配置"""
    return {
        'database_api': {
            'base_url': 'https://api.your-database.com/v1',
            'api_key': 'your-api-key-here',
            'timeout': 30
        },
        'batch_size': 100,
        'max_workers': 8,
        'query_params': {
            'status': 'active',
            'category': 'all'
        },
        'test_config': {
            'filter_params': {
                'similarity_threshold': 0.7,
                'current_date': '2024-08-15'
            }
        },
        'output_dirs': {
            'test_data': 'test_data/generated',
            'reports': 'test_reports'
        }
    }