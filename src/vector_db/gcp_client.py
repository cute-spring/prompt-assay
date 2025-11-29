"""
GCP向量数据库客户端实现

用于生产环境，支持GCP Vertex AI Vector Search或其他GCP向量数据库服务
"""

import os
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


try:
    from google.cloud import aiplatform
    from google.api_core import exceptions
    GCP_AVAILABLE = True
except ImportError:
    GCP_AVAILABLE = False
    logger.warning("GCP AI Platform not installed. Please install with: pip install google-cloud-aiplatform")


class GCPVectorClient:
    """GCP向量数据库客户端"""
    
    def __init__(self):
        if not GCP_AVAILABLE:
            raise ImportError("GCP AI Platform not installed. Please install with: pip install google-cloud-aiplatform")
        
        self.project_id = os.getenv('GCP_PROJECT_ID')
        self.location = os.getenv('GCP_LOCATION', 'us-central1')
        self.index_endpoint = os.getenv('GCP_INDEX_ENDPOINT')
        self.deployed_index_id = os.getenv('GCP_DEPLOYED_INDEX_ID')
        self.client = None
        self.connected = False
    
    def connect(self) -> bool:
        """连接到GCP向量数据库"""
        try:
            # 初始化GCP客户端
            aiplatform.init(project=self.project_id, location=self.location)
            
            # 获取索引端点
            if self.index_endpoint:
                index_endpoint = aiplatform.MatchingEngineIndexEndpoint(
                    index_endpoint_name=self.index_endpoint
                )
                self.client = index_endpoint
                self.connected = True
                logger.info(f"Connected to GCP Vector Search at {self.index_endpoint}")
                return True
            else:
                logger.error("GCP_INDEX_ENDPOINT environment variable is required")
                return False
                
        except exceptions.GoogleAPIError as e:
            logger.error(f"Failed to connect to GCP Vector Search: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """断开连接"""
        self.connected = False
        logger.info("Disconnected from GCP Vector Search")
    
    def create_collection(self, collection_name: str, metadata: Optional[Dict] = None) -> bool:
        """创建集合 - GCP中通常需要预先创建索引"""
        logger.warning("GCP Vector Search collections are typically pre-created in GCP console")
        return True
    
    def delete_collection(self, collection_name: str) -> bool:
        """删除集合 - GCP中通常通过控制台管理"""
        logger.warning("GCP Vector Search collections are typically managed through GCP console")
        return False
    
    def add_documents(
        self, 
        collection_name: str, 
        documents: List[Dict[str, Any]],
        embeddings: Optional[List[List[float]]] = None
    ) -> List[str]:
        """添加文档到集合 - GCP中通常通过批量导入"""
        logger.warning("GCP Vector Search typically uses batch import rather than real-time updates")
        
        # 返回模拟ID列表
        return [f"gcp_doc_{i}" for i in range(len(documents))]
    
    def query(
        self, 
        collection_name: str, 
        query_embedding: List[float],
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """查询相似向量"""
        if not self.connected:
            if not self.connect():
                return []
        
        try:
            # 执行查询
            response = self.client.find_neighbors(
                deployed_index_id=self.deployed_index_id,
                queries=[query_embedding],
                num_neighbors=top_k
            )
            
            # 格式化结果
            formatted_results = []
            for neighbor in response[0]:
                result = {
                    'id': neighbor.id,
                    'content': getattr(neighbor, 'content', ''),
                    'metadata': getattr(neighbor, 'metadata', {}),
                    'score': neighbor.distance
                }
                formatted_results.append(result)
            
            return formatted_results
            
        except exceptions.GoogleAPIError as e:
            logger.error(f"Failed to query GCP Vector Search: {e}")
            return []
    
    def query_by_text(
        self, 
        collection_name: str, 
        query_text: str,
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """通过文本查询相似向量 - 需要先转换为嵌入向量"""
        logger.warning("GCP Vector Search requires embeddings. Text query not directly supported.")
        return []
    
    def get_collection_info(self, collection_name: str) -> Dict[str, Any]:
        """获取集合信息"""
        if not self.connected:
            if not self.connect():
                return {}
        
        try:
            # 获取索引信息
            index = aiplatform.MatchingEngineIndex(index_name=collection_name)
            return {
                'name': collection_name,
                'display_name': index.display_name,
                'description': index.description,
                'metadata': index.metadata,
                'index_update_method': index.index_update_method
            }
        except exceptions.GoogleAPIError as e:
            logger.error(f"Failed to get info for collection {collection_name}: {e}")
            return {}
    
    def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            connected = self.connect()
            
            return {
                'status': 'healthy' if connected else 'unhealthy',
                'backend': 'gcp',
                'connected': connected,
                'project_id': self.project_id,
                'location': self.location,
                'index_endpoint': self.index_endpoint
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'backend': 'gcp',
                'connected': False,
                'error': str(e)
            }