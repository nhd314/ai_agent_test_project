import os
import uuid
from typing import List, Optional, Dict, Any
from datetime import datetime
import asyncio
import chromadb
import shutil
import PyPDF2
from app.models.knowledge_base import KnowledgeBase, Document, KnowledgeBaseCreate
from app.core.config import settings
from langchain_openai import OpenAIEmbeddings
# 创建全局实例
knowledge_service_instance = None

class KnowledgeService:
    def __init__(self):
        self.knowledge_bases: List[KnowledgeBase] = []
        self.documents: List[Document] = []
        self.knowledge_dir = os.path.join(os.getcwd(), "knowledge_bases")
        os.makedirs(self.knowledge_dir, exist_ok=True)

        # 初始化ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=os.path.join(self.knowledge_dir, "chroma_db"))

        # 使用简单的单词嵌入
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

        self.embeddings = SimpleEmbeddings()
        print("使用简单嵌入服务")

        # 初始化默认知识库
        self._init_default_knowledge_bases()

    async def get_all_knowledge_bases(self) -> List[KnowledgeBase]:
        """获取所有知识库"""
        return self.knowledge_bases
    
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

        return kb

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

        # 这里应该实现文档解析和分块逻辑
        # 简化处理，直接创建文档记录
        chunks = self._extract_text_and_chunk(file_path)

        doc = Document(
            id=str(uuid.uuid4()),
            knowledge_base_id=kb_id,
            filename=file.filename,
            file_type=file_ext,
            file_size=os.path.getsize(file_path),
            chunk_count=len(chunks),
            created_at=datetime.utcnow(),
            metadata={"chunks": chunks}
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

    def _extract_text_and_chunk(self, file_path: str) -> List[str]:
        """提取文本并分块（简化版本）"""
        file_ext = os.path.splitext(file_path)[1].lower()
        chunks = []

        if file_ext == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # 简单按段落分割
                paragraphs = content.split('\n\n')
                for para in paragraphs:
                    if para.strip():
                        # 进一步分块，每块最大500字符
                        for i in range(0, len(para), 500):
                            chunk = para[i:i+500].strip()
                            if chunk:
                                chunks.append(chunk)

        elif file_ext == '.pdf':
            # 使用PyPDF2提取PDF文本
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text = page.extract_text()
                        if text:
                            # 清理文本
                            text = self._clean_pdf_text(text)
                            # 按段落分割并分块
                            paragraphs = text.split('\n\n')
                            for para in paragraphs:
                                if para.strip():
                                    # 智能分块
                                    sub_chunks = self._smart_chunk(para, 500)
                                    chunks.extend(sub_chunks)
            except Exception as e:
                print(f"PDF提取失败: {e}")
                chunks = ["PDF文档处理失败"]

        elif file_ext in ['.doc', '.docx']:
            # 使用python-docx提取Word文本
            try:
                from docx import Document
                doc = Document(file_path)
                full_text = []

                # 提取段落和标题
                for para in doc.paragraphs:
                    if para.text.strip():
                        # 判断是否为标题
                        style_name = para.style.name.lower()
                        if 'heading' in style_name or '标题' in style_name:
                            full_text.append(f"\n{para.text}\n")
                        else:
                            full_text.append(para.text)

                # 提取表格
                for table in doc.tables:
                    table_text = []
                    for row in table.rows:
                        row_text = []
                        for cell in row.cells:
                            if cell.text.strip():
                                row_text.append(cell.text.strip())
                        if row_text:
                            table_text.append(" | ".join(row_text))

                    if table_text:
                        full_text.append(f"\n表格:\n" + "\n".join(table_text))

                # 合并并分块
                combined_text = '\n\n'.join(full_text)
                chunks = self._smart_chunk(combined_text, 500)

            except Exception as e:
                print(f"Word文档提取失败: {e}")
                chunks = ["Word文档处理失败"]

        elif file_ext == '.md':
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # 按标题分割
                sections = content.split('\n# ')
                for section in sections:
                    if section.strip():
                        # 进一步分块
                        for i in range(0, len(section), 500):
                            chunk = section[i:i+500].strip()
                            if chunk:
                                chunks.append(chunk)

        return chunks[:100]  # 限制最大块数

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

    def _smart_chunk(self, text: str, max_chars: int = 500) -> List[str]:
        """智能文本分块"""
        import re
        chunks = []

        # 按段落分割
        paragraphs = re.split(r'\n\s*\n', text)

        for para in paragraphs:
            if not para.strip():
                continue

            # 按句子分割长段落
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

    async def get_documents(self, kb_id: str) -> List[Document]:
        """获取知识库中的文档"""
        print(f"Getting documents for knowledge base {kb_id}")
        print(f"Total documents in service: {len(self.documents)}")
        for doc in self.documents:
            print(f"  - Document {doc.id} belongs to KB {doc.knowledge_base_id}")

        # 修复：使用 knowledge_base_id 字段来过滤文档
        result = [doc for doc in self.documents if doc.knowledge_base_id == kb_id]
        print(f"Found {len(result)} documents for KB {kb_id}")
        return result

    async def delete_document(self, kb_id: str, doc_id: str) -> bool:
        """删除文档"""
        for i, doc in enumerate(self.documents):
            if doc.id == doc_id and doc.knowledge_base_id == kb_id:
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

    async def _vectorize_and_store_document(self, doc: Document):
       """向量化文档块并存储到ChromaDB"""
       try:
           # 创建或获取集合
           collection_name = doc.knowledge_base_id
        
           # 检查集合是否存在，如果不存在则创建
           collections = self.chroma_client.list_collections()
           collection_exists = any(c == collection_name for c in collections)
        
           if not collection_exists:
               print(f"创建新的集合: {collection_name}")
               collection = self.chroma_client.create_collection(
                   name=collection_name,
                   metadata={"hnsw:space": "cosine"}  # 设置相似度计算方式
               )
           else:
               collection = self.chroma_client.get_collection(name=collection_name)
        
           # 准备文档数据
           chunks = doc.metadata.get("chunks", [])
           print(f"DEBUG: 文档 {doc.id} 有 {len(chunks)} 个文本块")

        # 如果没有chunks，尝试从文件解析
           if not chunks:
               print(f"文档 {doc.id} 没有文本块，尝试从文件解析...")
               kb_dir = os.path.join(self.knowledge_dir, doc.knowledge_base_id)
               file_path = os.path.join(kb_dir, doc.filename)

               if os.path.exists(file_path):
                # 解析文本并分块
                   chunks = self._extract_text_and_chunk(file_path)

                # 更新文档的metadata
                   doc.metadata["chunks"] = chunks
                   doc.chunk_count = len(chunks)

                   print(f"从文件解析出 {len(chunks)} 个文本块")
               else:
                   print(f"文件不存在: {file_path}")
                   return

        # 输出前几个文本块的预览
           for i, chunk in enumerate(chunks[:3]):
               print(f"DEBUG: 文本块 {i}: {chunk[:100]}...")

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

        # 向量化（同步）
           embeddings = self.embeddings.embed_documents(chunks)

        # 添加到ChromaDB（同步操作）
           print(f"开始添加 {len(chunks)} 个向量到ChromaDB...")

        # 直接使用chromadb的同步方法
           collection.add(
               embeddings=embeddings,
               documents=chunks,
               ids=ids,
               metadatas=metadatas
           )

           print(f"成功添加 {len(chunks)} 个向量到ChromaDB")

           print(f"已向量化并存储 {len(chunks)} 个文本块到文档 {doc.id}")

       except Exception as e:
           import traceback
           print(f"向量化文档 {doc.id} 时出错:")
           print(f"错误类型: {type(e).__name__}")
           print(f"错误信息: {str(e)}")
           print(f"错误详情: {traceback.format_exc()}")

    async def test_recall(self, doc_id: str, query: str, top_k: int = 5) -> Dict[str, Any]:
        """测试单个文档的召回效果"""
        print(f"DEBUG: ===== 开始测试召回 {doc_id} =====")
        doc = None
        for d in self.documents:
            if d.id == doc_id:
                doc = d
                break

        if not doc:
            raise ValueError("Document not found")

        # 检查文档是否有chunks
        chunks = doc.metadata.get("chunks", [])
        print(f"DEBUG: 文档有 {len(chunks)} 个文本块")

        # 如果没有chunks，尝试解析
        if not chunks:
            print(f"DEBUG: 文档没有文本块，尝试解析...")
            kb_dir = os.path.join(self.knowledge_dir, doc.knowledge_base_id)
            file_path = os.path.join(kb_dir, doc.filename)

            if os.path.exists(file_path):
                try:
                    chunks = self._extract_text_and_chunk(file_path)
                    doc.metadata["chunks"] = chunks
                    doc.chunk_count = len(chunks)
                    print(f"DEBUG: 解析出 {len(chunks)} 个文本块")

                    # 向量化存储
                    await self._vectorize_and_store_document(doc)
                except Exception as e:
                    print(f"DEBUG: 解析文档失败: {e}")

        results = []

        try:
            # 向量化查询
            query_embedding = self.embeddings.embed_query(query)
            print(f"查询'${query}'的向量维度: {len(query_embedding)}")

            # 在该文档的knowledge base中搜索
            print(f"doc.knowledge_base_id = {doc.knowledge_base_id}")
            print(f"doc.id = {doc.id}")

            collection = self.chroma_client.get_collection(name=doc.knowledge_base_id)

            # 执行相似度搜索
            search_results = collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where={"document_id": doc.id},  # 使用doc.id
                include=["documents", "metadatas", "distances"]
            )
            print(f"搜索成功，找到 {len(search_results.get('documents', [[]])[0])} 个结果")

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
            print(f"向量搜索出错，使用关键词搜索: {e}")

            # 检查是否有chunks
            chunks = doc.metadata.get("chunks", [])
            if not chunks:
                print(f"文档 {doc.id} 没有文本块，尝试解析...")
                kb_dir = os.path.join(self.knowledge_dir, doc.knowledge_base_id)
                file_path = os.path.join(kb_dir, doc.filename)

                if os.path.exists(file_path):
                    # 解析文本并分块
                    chunks = self._extract_text_and_chunk(file_path)
                    doc.metadata["chunks"] = chunks
                    doc.chunk_count = len(chunks)
                    print(f"解析出 {len(chunks)} 个文本块")

            # 回退到关键词搜索
            print(f"文档 {doc.id} 的文本块数量: {len(doc.metadata.get('chunks', []))}")
            result = await self._keyword_fallback_recall(doc, query, top_k)
            print(f"关键词搜索找到 {result['total']} 个结果")
            return result
        
    async def _keyword_fallback_recall(self, doc: Document, query: str, top_k: int = 5) -> Dict[str, Any]:
        """关键词搜索备用方案（召回测试）"""
        print(f"DEBUG: 开始关键词搜索")
        print(f"DEBUG: 文档 {doc.id} 有 {len(doc.metadata.get('chunks', []))} 个文本块")
        print(f"DEBUG: 查询词: '{query.lower()}'")

        results = []
        found_query = False
        found_lpl = False

        query_lower = query.lower()
        chunks = doc.metadata.get("chunks", [])

        if not chunks:
            print(f"ERROR: 文档 {doc.id} 没有文本块！")
            return {
                "document_id": doc.id,
                "document_name": doc.filename,
                "query": query,
                "results": [],
                "total": 0
            }

        print(f"DEBUG: 开始遍历 {len(chunks)} 个文本块...")
        for i, chunk in enumerate(chunks):
            # 检查是否包含查询词
            chunk_lower = chunk.lower()
            has_query = any(word in chunk_lower for word in query_lower.split())

            if has_query:
                found_query = True
                score = len([w for w in query_lower.split() if w in chunk_lower])
                results.append({
                    "content": chunk,
                    "chunk_index": i,
                    "score": score,
                    "distance": None
                })

                # 如果包含'lpl'，记录一下
                if 'lpl' in chunk_lower:
                    found_lpl = True
                    print(f"DEBUG: 在块 {i} 中找到'lpl': {chunk[:100]}...")

        print(f"DEBUG: 关键词搜索完成:")
        print(f"  - 包含查询词的块: {found_query}")
        print(f"  - 包含'lpl'的块: {found_lpl}")
        print(f"  - 找到 {len(results)} 个结果")

        # 按得分排序
        results.sort(key=lambda x: x["score"], reverse=True)

        return {
            "document_id": doc.id,
            "document_name": doc.filename,
            "query": query,
            "results": results[:top_k],
            "total": len(results)
        }
    async def delete_knowledge_base(self, kb_id: str) -> bool:
        """删除知识库"""
        for i, kb in enumerate(self.knowledge_bases):
            if kb.id == kb_id:
                # 删除所有文档
                documents = await self.get_documents(kb_id)
                for doc in documents:
                    await self.delete_document(kb_id, doc.id)

                # 删除目录
                kb_dir = os.path.join(self.knowledge_dir, kb_id)
                if os.path.exists(kb_dir):
                    shutil.rmtree(kb_dir)

                self.knowledge_bases.pop(i)
                return True
        return False


    async def search_knowledge_bases(self, query: str, kb_ids: List[str], top_k: int = 5) -> Dict[str, Any]:
        """搜索知识库"""
        results = []

        # 简化的搜索实现
        # 实际项目中应该使用向量数据库如Chroma、FAISS等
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
                            "document": doc.filename,
                            "content": chunk,
                            "score": len([w for w in query_lower.split() if w in chunk.lower()])
                        })

        # 按得分排序
        results.sort(key=lambda x: x["score"], reverse=True)

        return {
            "query": query,
            "results": results[:top_k],
            "total": len(results)
        }


def get_knowledge_service() -> KnowledgeService:
    """获取 KnowledgeService 单例实例"""
    global knowledge_service_instance
    if knowledge_service_instance is None:
        knowledge_service_instance = KnowledgeService()
    return knowledge_service_instance