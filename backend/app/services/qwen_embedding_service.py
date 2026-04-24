import os
from typing import List
import numpy as np
from dashscope import TextEmbedding
from app.core.config import settings

class QwenEmbeddingService:
    """通义千问嵌入服务"""

    def __init__(self):
        self.api_key = settings.QWEN_API_KEY or os.getenv('QWEN_API_KEY')
        if not self.api_key:
            raise ValueError("QWEN_API_KEY must be set")
        self.model = "text-embedding-v1"  # 通义千问的嵌入模型

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """嵌入多个文档"""
        embeddings = []
        for text in texts:
            result = TextEmbedding.call(
                model=self.model,
                input=text
            )
            if result.status_code == 200:
                embeddings.append(result.output['embeddings'][0])
            else:
                # 如果出错，返回零向量
                embeddings.append([0.0] * 768)  # 通义千问的嵌入维度
        return embeddings

    def embed_query(self, text: str) -> List[float]:
        """嵌入单个查询"""
        result = TextEmbedding.call(
            model=self.model,
            input=text
        )
        if result.status_code == 200:
            return result.output['embeddings'][0]
        else:
            return [0.0] * 768

def get_qwen_embedding_service():
    """获取通义千问嵌入服务实例"""
    return QwenEmbeddingService()