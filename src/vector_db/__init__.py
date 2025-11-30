"""
向量数据库抽象层

提供统一的向量数据库接口，支持多种后端：
- Chroma (本地开发环境)
- GCP Vector Search (生产环境)
- 其他向量数据库

设计原则：
1. 接口统一：所有向量数据库实现相同的接口
2. 配置驱动：通过环境变量或配置文件选择后端
3. 依赖隔离：避免硬编码依赖
4. 错误处理：统一的错误处理机制
"""

import os
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Union
import logging

logger = logging.getLogger(__name__)


class VectorDBClient(ABC):
    """向量数据库客户端抽象基类"""
    
    @abstractmethod
    def connect(self) -> bool:
        """连接到向量数据库"""
        pass
    
    @abstractmethod
    def disconnect(self):
        """断开连接"""
        pass
    
    @abstractmethod
    def create_collection(self, collection_name: str, metadata: Optional[Dict] = None) -> bool:
        """创建集合"""
        pass
    
    @abstractmethod
    def delete_collection(self, collection_name: str) -> bool:
        """删除集合"""
        pass
    
    @abstractmethod
    def add_documents(
        self, 
        collection_name: str, 
        documents: List[Dict[str, Any]],
        embeddings: Optional[List[List[float]]] = None
    ) -> List[str]:
        """添加文档到集合"""
        pass
    
    @abstractmethod
    def query(
        self, 
        collection_name: str, 
        query_embedding: List[float],
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """查询相似向量"""
        pass
    
    @abstractmethod
    def query_by_text(
        self, 
        collection_name: str, 
        query_text: str,
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """通过文本查询相似向量"""
        pass
    
    @abstractmethod
    def get_collection_info(self, collection_name: str) -> Dict[str, Any]:
        """获取集合信息"""
        pass
    
    @abstractmethod
    def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        pass


class VectorDBFactory:
    """向量数据库工厂类"""
    
    _clients = {}
    
    @classmethod
    def create_client(cls, backend_type: Optional[str] = None) -> VectorDBClient:
        """创建向量数据库客户端"""
        if backend_type is None:
            backend_type = os.getenv('VECTOR_DB_BACKEND', 'chroma')
        
        backend_type = backend_type.lower()
        
        if backend_type in cls._clients:
            return cls._clients[backend_type]
        
        try:
            if backend_type == 'chroma':
                from .chroma_client import ChromaClient
                client = ChromaClient()
            elif backend_type == 'gcp':
                from .gcp_client import GCPVectorClient
                client = GCPVectorClient()
            elif backend_type == 'mock':
                from .mock_text_client import MockTextVectorClient
                client = MockTextVectorClient()
            else:
                raise ValueError(f"Unsupported vector database backend: {backend_type}")
        except Exception as e:
            logger.warning(f"Failed to initialize backend '{backend_type}': {e}. Falling back to 'mock'.")
            from .mock_text_client import MockTextVectorClient
            client = MockTextVectorClient()
        
        cls._clients[backend_type] = client
        return client
    
    @classmethod
    def get_available_backends(cls) -> List[str]:
        """获取可用的后端列表"""
        return ['chroma', 'gcp', 'mock']


# 全局客户端实例
_vector_db_client: Optional[VectorDBClient] = None


def get_vector_db_client() -> VectorDBClient:
    """获取全局向量数据库客户端"""
    global _vector_db_client
    if _vector_db_client is None:
        _vector_db_client = VectorDBFactory.create_client()
    return _vector_db_client


def set_vector_db_client(client: VectorDBClient):
    """设置全局向量数据库客户端"""
    global _vector_db_client
    _vector_db_client = client
