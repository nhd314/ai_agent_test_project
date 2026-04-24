import os
import uuid
import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime
import shutil
import PyPDF2
from docx import Document as DocxDocument
import markdown
import chromadb
import numpy as np
from langchain_openai import OpenAIEmbeddings
from app.models.knowledge_base import KnowledgeBase, Document, KnowledgeBaseCreate
from app.core.config import settings

class EnhancedKnowledgeService:
    def __init__(self):
        self.knowledge_bases: List[KnowledgeBase] = []
        self.documents: List[Document] = []
        self.knowledge_dir = os.path.join(os.getcwd(), "knowledge_bases")
        os.makedirs(self.knowledge_dir, exist_ok=True)

        # 初始化ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=os.path.join(self.knowledge_dir, "chroma_db"))

        # 使用简单的单词嵌入
        self.embeddings = SimpleEmbeddings()
        print("使用简单嵌入服务")

        # 初始化默认知识库
        self._init_default_knowledge_bases()

    async def get_all_knowledge_bases(self) -> List[KnowledgeBase]:
        """获取所有知识库"""
        return self.knowledge_bases

    async def get_knowledge_base(self, kb_id: str) -> Optional[KnowledgeBase]:
        """获取指定知识库"""
        for kb in self.knowledge_bases:
            if kb.id == kb_id:
                return kb
        return None

    async def get_knowledge_base_by_name(self, name: str) -> Optional[KnowledgeBase]:
        """根据名称获取知识库"""
        for kb in self.knowledge_bases:
            if kb.name == name:
                return kb
        return None

    def _init_default_knowledge_bases(self):
        """初始化默认知识库"""
        default_kbs = [
            {"name": "技术文档", "description": "存储技术相关文档"},
            {"name": "产品资料", "description": "存储产品相关资料"},
            {"name": "用户手册", "description": "存储用户使用手册"}
        ]

        for kb_data in default_kbs:
            # 检查是否已存在
            existing = None
            for kb in self.knowledge_bases:
                if kb.name == kb_data["name"]:
                    existing = kb
                    break

            if not existing:
                kb = KnowledgeBase(
                    id=str(uuid.uuid4()),
                    name=kb_data["name"],
                    description=kb_data["description"],
                    document_count=0,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                self.knowledge_bases.append(kb)
                print(f"Initialized default KB: {kb.name}")

                # 创建ChromaDB collection
                try:
                    self.chroma_client.get_or_create_collection(name=kb.id)
                    print(f"Created ChromaDB collection for KB: {kb.name}")
                except Exception as e:
                    print(f"Failed to create ChromaDB collection for KB {kb.name}: {e}")

    async def create_knowledge_base(self, name: str, description: Optional[str] = None) -> KnowledgeBase:
        """创建知识库"""
        kb = KnowledgeBase(
            id=str(uuid.uuid4()),
            name=name,
            description=description,
            document_count=0,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.knowledge_bases.append(kb)

        # 创建物理存储目录
        kb_dir = os.path.join(self.knowledge_dir, kb.id)
        os.makedirs(kb_dir, exist_ok=True)

        # 创建ChromaDB collection
        try:
            self.chroma_client.get_or_create_collection(name=kb.id)
        except Exception as e:
            print(f"Failed to create ChromaDB collection for KB {name}: {e}")

        return kb

    def _extract_text_from_pdf(self, file_path: str) -> List[str]:
        """从PDF文件提取文本"""
        try:
            # 直接使用PyPDF2，避免导入问题
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                chunks = []

                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    if text:
                        # 清理文本并分块
                        text = self._clean_pdf_text(text)
                        # 按段落和长度分块
                        sub_chunks = self._chunk_text(text)
                        chunks.extend(sub_chunks)

                if not chunks:
                    return ["无法从PDF提取文本"]

                return chunks[:100]  # 限制最大块数
        except Exception as e:
            print(f"Error extracting PDF text: {e}")
            return [f"读取PDF文档失败: {str(e)}"]

    def _extract_text_from_docx(self, file_path: str) -> List[str]:
        """从Word文档提取文本"""
        try:
            # 直接使用python-docx，避免导入问题
            doc = DocxDocument(file_path)
            chunks = []
            full_text = []

            # 提取段落
            for para in doc.paragraphs:
                if para.text.strip():
                    full_text.append(para.text)

            # 提取表格
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            full_text.append(f"[表格] {cell.text}")

            if full_text:
                # 合并文本并分块
                combined_text = '\n\n'.join(full_text)
                chunks = self._chunk_text(combined_text)

            if not chunks:
                return ["无法从Word文档提取文本"]

            return chunks[:100]  # 限制最大块数
        except Exception as e:
            print(f"Error extracting DOCX text: {e}")
            return [f"读取Word文档失败: {str(e)}"]

    def _clean_pdf_text(self, text: str) -> str:
        """清理PDF提取的文本"""
        import re
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)
        # 移除PDF特殊字符
        text = re.sub(r'[^\x00-\x7F一-鿿　-〿＀-￯\w\s\.,;:!?()\-\[\]{}"\'<>]', '', text)
        # 移除页码
        text = re.sub(r'\b\d+\s*页\b', '', text)
        return text.strip()

    def _chunk_text(self, text: str, max_chars: int = 500) -> List[str]:
        """智能文本分块"""
        import re
        chunks = []

        # 1. 按段落分割
        paragraphs = re.split(r'\n\s*\n', text)

        for para in paragraphs:
            if not para.strip():
                continue

            # 2. 按句子分割长段落
            sentences = re.split(r'[。！？；\n]', para)
            current_chunk = ""

            for sentence in sentences:
                sentence = sentence.strip()
                if not sentence:
                    continue

                # 如果句子加上当前块不超过限制
                if len(current_chunk) + len(sentence) + 1 <= max_chars:
                    if current_chunk:
                        current_chunk += " "
                    current_chunk += sentence
                else:
                    # 保存当前块
                    if current_chunk:
                        chunks.append(current_chunk)
                    # 重置当前块
                    current_chunk = sentence

                    # 如果句子本身太长，强制分割
                    if len(sentence) > max_chars:
                        for i in range(0, len(sentence), max_chars):
                            chunk = sentence[i:i+max_chars].strip()
                            if chunk:
                                chunks.append(chunk)
                        current_chunk = ""

            # 添加最后一个块
            if current_chunk:
                chunks.append(current_chunk)

        return chunks

    def _extract_text_from_txt(self, file_path: str) -> List[str]:
        """从TXT文件提取文本"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # 使用统一的分块逻辑
                return self._chunk_text(content)
        except Exception as e:
            print(f"Error extracting TXT text: {e}")
            return [f"读取文本文件失败: {str(e)}"]

    def _extract_text_from_md(self, file_path: str) -> List[str]:
        """从Markdown文件提取文本"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # 简单转换Markdown为纯文本
                lines = content.split('\n')
                plain_text = []

                for line in lines:
                    # 移除Markdown标记，保留文本
                    clean_line = line.strip()
                    if clean_line.startswith('# '):
                        plain_text.append(clean_line[2:])  # 移除#
                    elif clean_line.startswith('## '):
                        plain_text.append(clean_line[3:])  # 移除##
                    elif clean_line.startswith('### '):
                        plain_text.append(clean_line[4:])  # 移除###
                    elif clean_line and not clean_line.startswith('- '):
                        plain_text.append(clean_line)

                # 合并文本并使用统一分块逻辑
                combined_text = '\n\n'.join(plain_text)
                return self._chunk_text(combined_text)
        except Exception as e:
            print(f"Error extracting MD text: {e}")
            return [f"读取Markdown文件失败: {str(e)}"]

    async def process_document(self, kb_id: str, file) -> Dict[str, Any]:
        """处理上传的文档"""
        kb = await self.get_knowledge_base(kb_id)
        if not kb:
            raise ValueError("Knowledge base not found")

        # 检查文件类型
        allowed_extensions = {'.txt', '.pdf', '.doc', '.docx', '.md'}
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in allowed_extensions:
            raise ValueError(f"Unsupported file type: {file_ext}")

        # 保存文件
        kb_dir = os.path.join(self.knowledge_dir, kb_id)
        file_path = os.path.join(kb_dir, file.filename)
        print(f"Saving file to: {file_path}")

        # 使用异步方式保存文件
        async def save_file():
            content = await file.read()
            with open(file_path, "wb") as buffer:
                buffer.write(content)

        await save_file()
        print(f"File saved successfully")

        # 提取文本和分块
        chunks = []
        if file_ext == '.pdf':
            chunks = self._extract_text_from_pdf(file_path)
        elif file_ext == '.doc':
            chunks = self._extract_text_from_docx(file_path)
        elif file_ext == '.docx':
            chunks = self._extract_text_from_docx(file_path)
        elif file_ext == '.txt':
            chunks = self._extract_text_from_txt(file_path)
        elif file_ext == '.md':
            chunks = self._extract_text_from_md(file_path)

        print(f"提取到 {len(chunks)} 个文本块")
        if chunks:
            print(f"第一个预览: {chunks[0][:100]}...")

        # 创建文档记录
        doc = Document(
            id=str(uuid.uuid4()),
            knowledge_base_id=kb_id,
            filename=file.filename,
            file_type=file_ext,
            file_size=os.path.getsize(file_path),
            chunk_count=len(chunks),
            created_at=datetime.utcnow(),
            metadata={
                "chunks": chunks,
                "file_path": file_path
            }
        )

        self.documents.append(doc)
        print(f"Document added to service: {doc.id} for KB: {doc.knowledge_base_id}")

        # 向量化并存储到ChromaDB
        await self._vectorize_and_store_document(doc)

        # 更新知识库文档计数
        kb.document_count += 1
        kb.updated_at = datetime.utcnow()

        return {
            "id": doc.id,
            "filename": doc.filename,
            "chunk_count": doc.chunk_count,
            "message": "Document processed successfully"
        }

    async def _vectorize_and_store_document(self, doc: Document):
        """向量化文档块并存储到ChromaDB"""
        try:
            collection = self.chroma_client.get_collection(name=doc.knowledge_base_id)

            # 准备文档数据
            chunks = doc.metadata.get("chunks", [])
            if not chunks:
                return

            # 创建ID和元数据
            ids = [f"{doc.id}_{i}" for i in range(len(chunks))]
            metadatas = [
                {
                    "document_id": doc.id,
                    "filename": doc.filename,
                    "chunk_index": i,
                    "content": chunk
                }
                for i, chunk in enumerate(chunks)
            ]

            # 向量化（异步）
            embeddings = await asyncio.to_thread(
                self.embeddings.embed_documents,
                chunks
            )

            # 添加到ChromaDB
            collection.add(
                embeddings=embeddings,
                documents=chunks,
                ids=ids,
                metadatas=metadatas
            )

            print(f"Vectorized and stored {len(chunks)} chunks for document {doc.id}")

        except Exception as e:
            print(f"Error vectorizing document {doc.id}: {e}")

    async def get_documents(self, kb_id: str) -> List[Document]:
        """获取知识库中的文档"""
        print(f"Getting documents for knowledge base {kb_id}")
        print(f"Total documents in service: {len(self.documents)}")

        result = [doc for doc in self.documents if doc.knowledge_base_id == kb_id]
        print(f"Found {len(result)} documents for KB {kb_id}")
        return result

    async def get_document_detail(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """获取文档详情"""
        for doc in self.documents:
            if doc.id == doc_id:
                return {
                    "id": doc.id,
                    "knowledge_base_id": doc.knowledge_base_id,
                    "filename": doc.filename,
                    "file_type": doc.file_type,
                    "file_size": doc.file_size,
                    "chunk_count": doc.chunk_count,
                    "created_at": doc.created_at,
                    "chunks": doc.metadata.get("chunks", []),
                    "metadata": doc.metadata
                }
        return None

    async def delete_document(self, kb_id: str, doc_id: str) -> bool:
        """删除文档"""
        for i, doc in enumerate(self.documents):
            if doc.id == doc_id and doc.knowledge_base_id == kb_id:
                # 从ChromaDB中删除
                try:
                    collection = self.chroma_client.get_collection(name=kb_id)
                    chunks = doc.metadata.get("chunks", [])
                    ids_to_delete = [f"{doc.id}_{i}" for i in range(len(chunks))]
                    collection.delete(ids=ids_to_delete)
                    print(f"Removed {len(ids_to_delete)} vectors from ChromaDB")
                except Exception as e:
                    print(f"Error removing vectors from ChromaDB: {e}")

                # 删除物理文件
                kb_dir = os.path.join(self.knowledge_dir, kb_id)
                file_path = os.path.join(kb_dir, doc.filename)
                if os.path.exists(file_path):
                    os.remove(file_path)

                self.documents.pop(i)

                # 更新知识库计数
                kb = await self.get_knowledge_base(kb_id)
                if kb:
                    kb.document_count -= 1
                    kb.updated_at = datetime.utcnow()

                return True
        return False

    async def delete_knowledge_base(self, kb_id: str) -> bool:
        """删除知识库"""
        for i, kb in enumerate(self.knowledge_bases):
            if kb.id == kb_id:
                # 删除所有文档
                documents = await self.get_documents(kb_id)
                for doc in documents:
                    await self.delete_document(kb_id, doc.id)

                # 从ChromaDB删除collection
                try:
                    self.chroma_client.delete_collection(name=kb_id)
                    print(f"Deleted ChromaDB collection for KB {kb_id}")
                except Exception as e:
                    print(f"Error deleting ChromaDB collection: {e}")

                # 删除目录
                kb_dir = os.path.join(self.knowledge_dir, kb_id)
                if os.path.exists(kb_dir):
                    shutil.rmtree(kb_dir)

                self.knowledge_bases.pop(i)
                return True
        return False

    async def search_knowledge_bases(self, query: str, kb_ids: List[str], top_k: int = 5) -> Dict[str, Any]:
        """搜索知识库（使用向量搜索）"""
        results = []

        try:
            # 向量化查询
            query_embedding = await asyncio.to_thread(
                self.embeddings.embed_query,
                query
            )

            # 在每个知识库中搜索
            for kb_id in kb_ids:
                try:
                    collection = self.chroma_client.get_collection(name=kb_id)
                    kb = await self.get_knowledge_base(kb_id)

                    if not kb:
                        continue

                    # 执行相似度搜索
                    search_results = collection.query(
                        query_embeddings=[query_embedding],
                        n_results=top_k,
                        include=["documents", "metadatas", "distances"]
                    )

                    # 处理搜索结果
                    if search_results["documents"]:
                        for i, doc in enumerate(search_results["documents"][0]):
                            metadata = search_results["metadatas"][0][i]
                            distance = search_results["distances"][0][i]

                            results.append({
                                "knowledge_base": kb.name,
                                "document_id": metadata.get("document_id"),
                                "filename": metadata.get("filename"),
                                "content": doc,
                                "score": 1 - distance,  # 转换距离为相似度分数
                                "chunk_index": metadata.get("chunk_index"),
                                "distance": distance
                            })

                except Exception as e:
                    print(f"Error searching in KB {kb_id}: {e}")
                    continue

            # 按相似度排序
            results.sort(key=lambda x: x["score"], reverse=True)

            return {
                "query": query,
                "results": results[:top_k],
                "total": len(results)
            }

        except Exception as e:
            print(f"Error searching knowledge bases: {e}")
            # 如果向量搜索失败，回退到关键词搜索
            return await self._keyword_fallback_search(query, kb_ids, top_k)

    async def _keyword_fallback_search(self, query: str, kb_ids: List[str], top_k: int = 5) -> Dict[str, Any]:
        """关键词搜索备用方案"""
        results = []

        for kb_id in kb_ids:
            kb = await self.get_knowledge_base(kb_id)
            if not kb:
                continue

            docs = await self.get_documents(kb_id)

            for doc in docs:
                # 简单的关键词匹配
                query_lower = query.lower()
                for chunk in doc.metadata.get("chunks", []):
                    if any(word in chunk.lower() for word in query_lower.split()):
                        results.append({
                            "knowledge_base": kb.name,
                            "document_id": doc.id,
                            "filename": doc.filename,
                            "content": chunk,
                            "score": len([w for w in query_lower.split() if w in chunk.lower()]),
                            "chunk_index": None,
                            "distance": None
                        })

        # 按得分排序
        results.sort(key=lambda x: x["score"], reverse=True)

        return {
            "query": query,
            "results": results[:top_k],
            "total": len(results)
        }

    async def test_recall(self, doc_id: str, query: str, top_k: int = 5) -> Dict[str, Any]:
        """测试单个文档的召回效果"""
        doc = None
        for d in self.documents:
            if d.id == doc_id:
                doc = d
                break

        if not doc:
            raise ValueError("Document not found")

        results = []

        try:
            # 向量化查询
            query_embedding = await asyncio.to_thread(
                self.embeddings.embed_query,
                query
            )

            # 在该文档的knowledge base中搜索
            collection = self.chroma_client.get_collection(name=doc.knowledge_base_id)

            # 执行相似度搜索
            search_results = collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where={"document_id": doc_id},  # 筛选特定文档
                include=["documents", "metadatas", "distances"]
            )

            # 处理搜索结果
            if search_results["documents"]:
                for i, doc_content in enumerate(search_results["documents"][0]):
                    metadata = search_results["metadatas"][0][i]
                    distance = search_results["distances"][0][i]

                    results.append({
                        "content": doc_content,
                        "chunk_index": metadata.get("chunk_index"),
                        "score": 1 - distance,
                        "distance": distance
                    })

            return {
                "document_id": doc_id,
                "document_name": doc.filename,
                "query": query,
                "results": results,
                "total": len(results)
            }

        except Exception as e:
            print(f"Error in recall test: {e}")
            # 回退到关键词搜索
            return await self._keyword_fallback_recall(doc, query, top_k)

    async def _keyword_fallback_recall(self, doc: Document, query: str, top_k: int = 5) -> Dict[str, Any]:
        """关键词搜索备用方案（召回测试）"""
        results = []

        query_lower = query.lower()
        chunks = doc.metadata.get("chunks", [])

        for i, chunk in enumerate(chunks):
            score = len([w for w in query_lower.split() if w in chunk.lower()])
            if score > 0:
                results.append({
                    "content": chunk,
                    "chunk_index": i,
                    "score": score,
                    "distance": None
                })

        # 按得分排序
        results.sort(key=lambda x: x["score"], reverse=True)

        return {
            "document_id": doc.id,
            "document_name": doc.filename,
            "query": query,
            "results": results[:top_k],
            "total": len(results)
        }

# 全局实例
knowledge_service_instance = None

class SimpleEmbeddings:
    """简单的基于单词频率的嵌入服务"""
    def __init__(self):
        self.vocab = set()

    def _get_text_vector(self, text):
        """将文本转换为简单的向量"""
        import re
        words = re.findall(r'\w+', text.lower())
        vector = [0] * 1000  # 简单的固定维度

        for word in words:
            # 简单的哈希函数
            hash_val = hash(word) % 1000
            if hash_val >= 0:
                vector[hash_val] = 1

        return vector

    def embed_documents(self, texts):
        """嵌入多个文档"""
        return [self._get_text_vector(text) for text in texts]

    def embed_query(self, text):
        """嵌入查询"""
        return self._get_text_vector(text)

def get_knowledge_service() -> EnhancedKnowledgeService:
    """获取EnhancedKnowledgeService单例实例"""
    global knowledge_service_instance
    if knowledge_service_instance is None:
        knowledge_service_instance = EnhancedKnowledgeService()
    return knowledge_service_instance