"""
Chroma向量数据库客户端实现

用于本地开发和测试环境
"""

import os
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


try:
    import chromadb
    from chromadb.config import Settings
    from chromadb.errors import ChromaError
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    logger.warning("Chroma not installed. Please install with: pip install chromadb")


class ChromaClient:
    """Chroma向量数据库客户端"""
    
    def __init__(self, persist_directory: Optional[str] = None):
        if not CHROMA_AVAILABLE:
            raise ImportError("Chroma not installed. Please install with: pip install chromadb")
        
        self.persist_directory = persist_directory or os.getenv(
            'CHROMA_PERSIST_DIR', 
            os.path.join(os.getcwd(), 'chroma_db')
        )
        self.client = None
        self.connected = False
    
    def connect(self) -> bool:
        """连接到Chroma数据库"""
        try:
            self.client = chromadb.Client(
                Settings(
                    persist_directory=self.persist_directory,
                    anonymized_telemetry=False
                )
            )
            self.connected = True
            logger.info(f"Connected to Chroma DB at {self.persist_directory}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Chroma DB: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """断开连接"""
        if self.client:
            try:
                self.client.clear_system_cache()
                self.connected = False
                logger.info("Disconnected from Chroma DB")
            except Exception as e:
                logger.error(f"Error disconnecting from Chroma DB: {e}")
    
    def create_collection(self, collection_name: str, metadata: Optional[Dict] = None) -> bool:
        """创建集合"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            self.client.get_or_create_collection(
                name=collection_name,
                metadata=metadata or {}
            )
            logger.info(f"Created collection: {collection_name}")
            return True
        except ChromaError as e:
            logger.error(f"Failed to create collection {collection_name}: {e}")
            return False
    
    def delete_collection(self, collection_name: str) -> bool:
        """删除集合"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            self.client.delete_collection(collection_name)
            logger.info(f"Deleted collection: {collection_name}")
            return True
        except ChromaError as e:
            logger.error(f"Failed to delete collection {collection_name}: {e}")
            return False
    
    def add_documents(
        self, 
        collection_name: str, 
        documents: List[Dict[str, Any]],
        embeddings: Optional[List[List[float]]] = None
    ) -> List[str]:
        """添加文档到集合"""
        if not self.connected:
            if not self.connect():
                return []
        
        try:
            collection = self.client.get_collection(collection_name)
            
            # 提取文档内容、ID和元数据
            ids = []
            texts = []
            metadatas = []
            
            for i, doc in enumerate(documents):
                doc_id = doc.get('id', f"doc_{i}_{hash(str(doc))}")
                ids.append(doc_id)
                texts.append(doc.get('content', ''))
                
                # 复制元数据，排除content字段，并确保值为基本类型
                metadata = {}
                for k, v in doc.items():
                    if k not in ['id', 'content']:
                        if isinstance(v, (str, int, float, bool)) or v is None:
                            metadata[k] = v
                        elif isinstance(v, dict):
                            # 将字典转换为字符串
                            metadata[k] = str(v)
                        else:
                            metadata[k] = str(v)
                metadatas.append(metadata)
            
            if embeddings:
                collection.add(
                    ids=ids,
                    embeddings=embeddings,
                    metadatas=metadatas,
                    documents=texts
                )
            else:
                collection.add(
                    ids=ids,
                    metadatas=metadatas,
                    documents=texts
                )
            
            logger.info(f"Added {len(ids)} documents to collection {collection_name}")
            return ids
            
        except ChromaError as e:
            logger.error(f"Failed to add documents to collection {collection_name}: {e}")
            return []
    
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
            collection = self.client.get_collection(collection_name)
            
            # 转换过滤器格式
            chroma_filters = None
            if filters:
                chroma_filters = {"$and": [{"metadata": {k: v}} for k, v in filters.items()]}
            
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=chroma_filters
            )
            
            # 格式化结果
            formatted_results = []
            for i in range(len(results['ids'][0])):
                result = {
                    'id': results['ids'][0][i],
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'score': results['distances'][0][i] if results['distances'] else 0.0
                }
                formatted_results.append(result)
            
            return formatted_results
            
        except ChromaError as e:
            logger.error(f"Failed to query collection {collection_name}: {e}")
            return []
    
    def query_by_text(
        self, 
        collection_name: str, 
        query_text: str,
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """通过文本查询相似向量"""
        if not self.connected:
            if not self.connect():
                return []
        
        try:
            collection = self.client.get_collection(collection_name)
            
            # 转换过滤器格式
            chroma_filters = None
            if filters:
                chroma_filters = {"$and": [{"metadata": {k: v}} for k, v in filters.items()]}
            
            results = collection.query(
                query_texts=[query_text],
                n_results=top_k,
                where=chroma_filters
            )
            
            # 格式化结果
            formatted_results = []
            for i in range(len(results['ids'][0])):
                result = {
                    'id': results['ids'][0][i],
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'score': results['distances'][0][i] if results['distances'] else 0.0
                }
                formatted_results.append(result)
            
            return formatted_results
            
        except ChromaError as e:
            logger.error(f"Failed to query collection {collection_name} by text: {e}")
            return []
    
    def get_collection_info(self, collection_name: str) -> Dict[str, Any]:
        """获取集合信息"""
        if not self.connected:
            if not self.connect():
                return {}
        
        try:
            collection = self.client.get_collection(collection_name)
            count = collection.count()
            return {
                'name': collection_name,
                'count': count,
                'metadata': collection.metadata
            }
        except ChromaError as e:
            logger.error(f"Failed to get info for collection {collection_name}: {e}")
            return {}
    
    def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            if not self.connected:
                connected = self.connect()
            else:
                connected = True
            
            return {
                'status': 'healthy' if connected else 'unhealthy',
                'backend': 'chroma',
                'connected': connected,
                'persist_directory': self.persist_directory
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'backend': 'chroma',
                'connected': False,
                'error': str(e)
            }