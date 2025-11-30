"""
数据库API客户端模块
用于从外部系统获取真实测试用例数据，支持Mock模式
"""

import requests
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)


class DatabaseAPIClient:
    def __init__(self, base_url: str, api_key: str, timeout: int = 30, mock_mode: bool = False):
        """
        初始化数据库API客户端
        
        Args:
            base_url: API基础URL
            api_key: API认证密钥
            timeout: 请求超时时间(秒)
            mock_mode: 是否启用Mock模式
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.timeout = timeout
        self.mock_mode = mock_mode
        self.session = requests.Session()
        
        if not mock_mode:
            self.session.headers.update({
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json',
                'User-Agent': 'Prompt-Assay-Testing-Framework/1.0'
            })

    def _load_mock_data(self) -> List[Dict[str, Any]]:
        """加载Mock测试用例数据"""
        try:
            import json
            from pathlib import Path
            
            # 从test_data目录加载mock数据
            mock_file = Path(__file__).parent.parent.parent / "test_data" / "mock_test_cases.json"
            if mock_file.exists():
                with open(mock_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('test_cases', [])
            else:
                # 如果文件不存在，返回基本mock数据
                return [
                    {
                        "case_id": "MOCK_001",
                        "content_text": "Mock测试用例内容",
                        "title": "Mock测试用例",
                        "tags": ["mock", "test"],
                        "valid_from": "2024-01-01",
                        "valid_to": "2024-12-31",
                        "relevance_score": 0.8,
                        "category": "mock",
                        "status": "active"
                    }
                ]
        except Exception as e:
            logger.warning(f"加载Mock数据失败: {e}")
            return []

    def _filter_mock_cases(self, cases: List[Dict[str, Any]], 
                         query_params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """过滤Mock测试用例"""
        if not query_params:
            return cases
        
        filtered = cases
        
        # 按分类过滤
        if 'category' in query_params:
            filtered = [case for case in filtered if case.get('category') == query_params['category']]
        
        # 按状态过滤
        if 'status' in query_params:
            filtered = [case for case in filtered if case.get('status') == query_params['status']]
        
        # 按标签过滤
        if 'tag' in query_params:
            filtered = [case for case in filtered if query_params['tag'] in case.get('tags', [])]
        
        # 按最小分数过滤
        if 'min_score' in query_params:
            filtered = [case for case in filtered if case.get('relevance_score', 0) >= query_params['min_score']]
        
        return filtered

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def get_test_cases(self, 
                      query_params: Optional[Dict[str, Any]] = None,
                      batch_size: int = 100,
                      offset: int = 0) -> List[Dict[str, Any]]:
        """
        获取测试用例数据
        
        Args:
            query_params: 查询参数
            batch_size: 每批数据量
            offset: 偏移量
            
        Returns:
            测试用例列表
        """
        
        # Mock模式处理
        if self.mock_mode:
            mock_cases = self._load_mock_data()
            filtered_cases = self._filter_mock_cases(mock_cases, query_params)
            
            # 分页处理
            start_idx = offset
            end_idx = offset + batch_size
            return filtered_cases[start_idx:end_idx]
        
        # 真实API调用
        params = {
            'limit': batch_size,
            'offset': offset,
            **(query_params or {})
        }
        
        try:
            response = self.session.get(
                f"{self.base_url}/test-cases",
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            data = response.json()
            return data.get('results', [])
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API请求失败: {e}")
            raise

    def get_test_case_by_id(self, case_id: str) -> Optional[Dict[str, Any]]:
        """根据ID获取单个测试用例"""
        
        # Mock模式处理
        if self.mock_mode:
            mock_cases = self._load_mock_data()
            for case in mock_cases:
                if case.get('case_id') == case_id:
                    return case
            logger.warning(f"Mock测试用例 {case_id} 不存在")
            return None
        
        # 真实API调用
        try:
            response = self.session.get(
                f"{self.base_url}/test-cases/{case_id}",
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"测试用例 {case_id} 不存在")
                return None
            raise

    def get_batch_test_cases(self, 
                           query_params: Optional[Dict[str, Any]] = None,
                           max_cases: int = 1000) -> List[Dict[str, Any]]:
        """
        批量获取测试用例（支持分页）
        
        Args:
            query_params: 查询参数
            max_cases: 最大获取数量
            
        Returns:
            测试用例列表
        """
        all_cases = []
        offset = 0
        batch_size = min(200, max_cases)
        
        while len(all_cases) < max_cases:
            cases = self.get_test_cases(query_params, batch_size, offset)
            if not cases:
                break
            
            all_cases.extend(cases)
            offset += len(cases)
            
            if len(cases) < batch_size:
                break
        
        return all_cases[:max_cases]

    def get_test_cases_by_category(self, 
                                 category: str,
                                 limit: int = 50) -> List[Dict[str, Any]]:
        """按分类获取测试用例"""
        return self.get_batch_test_cases(
            {'category': category, 'status': 'active'},
            limit
        )

    def health_check(self) -> bool:
        """检查API服务状态"""
        
        # Mock模式总是返回健康状态
        if self.mock_mode:
            return True
        
        # 真实API调用
        try:
            response = self.session.get(
                f"{self.base_url}/health",
                timeout=10
            )
            return response.status_code == 200
        except:
            return False


# 工厂函数，便于依赖注入
def create_database_client(config: Dict[str, Any]) -> DatabaseAPIClient:
    """创建数据库客户端实例"""
    
    # 检查是否启用Mock模式
    mock_mode = config.get('mock_mode', False)
    
    if mock_mode:
        # Mock模式配置
        mock_config = config.get('mock_api', {})
        client_config = mock_config.get('client', {})
        
        return DatabaseAPIClient(
            base_url=client_config.get('base_url', 'http://localhost:8000'),
            api_key=client_config.get('api_key', 'mock_api_key'),
            timeout=client_config.get('timeout', 10),
            mock_mode=True
        )
    else:
        # 真实API配置
        return DatabaseAPIClient(
            base_url=config['database_api']['base_url'],
            api_key=config['database_api']['api_key'],
            timeout=config['database_api'].get('timeout', 30),
            mock_mode=False
        )