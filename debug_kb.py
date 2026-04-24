#!/usr/bin/env python3
"""
Debug KnowledgeService state
"""

import sys
import os
sys.path.append('backend')

from app.services.knowledge_service import get_knowledge_service
import asyncio

async def debug_knowledge_service():
    service = get_knowledge_service()

    print("=== KnowledgeService Debug Info ===")
    print(f"Knowledge bases in memory: {len(service.knowledge_bases)}")
    for kb in service.knowledge_bases:
        print(f"  - KB: {kb.id} - {kb.name} (Docs: {kb.document_count})")

    print(f"\nDocuments in memory: {len(service.documents)}")
    for doc in service.documents:
        print(f"  - Doc: {doc.id} - {doc.filename} (KB: {doc.knowledge_base_id})")

    print(f"\nKnowledge dir: {service.knowledge_dir}")
    if os.path.exists(service.knowledge_dir):
        for item in os.listdir(service.knowledge_dir):
            path = os.path.join(service.knowledge_dir, item)
            if os.path.isdir(path):
                print(f"  - Dir: {item}")
                files = os.listdir(path)
                print(f"    Files: {len(files)}")
                for f in files:
                    print(f"      - {f}")

    # 从文件系统创建一些测试文档
    if service.knowledge_bases and len(service.documents) == 0:
        print("\n=== Creating test documents ===")
        kb = service.knowledge_bases[0]
        test_file = os.path.join(service.knowledge_dir, kb.id, "test.txt")
        with open(test_file, "w", encoding="utf-8") as f:
            f.write("这是一个测试文档\n用于测试知识库功能")

        # 创建文档对象
        from datetime import datetime
        from app.models.knowledge_base import Document
        import uuid

        test_doc = Document(
            id=str(uuid.uuid4()),
            knowledge_base_id=kb.id,
            filename="test.txt",
            file_type=".txt",
            file_size=os.path.getsize(test_file),
            chunk_count=1,
            created_at=datetime.utcnow(),
            metadata={"chunks": ["这是一个测试文档\n用于测试知识库功能"]}
        )

        service.documents.append(test_doc)
        kb.document_count = 1
        print(f"Created test document: {test_doc.id}")

    # 测试获取特定知识库的文档
    if service.knowledge_bases:
        kb = service.knowledge_bases[0]
        print(f"\n=== Testing get_documents for KB: {kb.id} ===")
        docs = await service.get_documents(kb.id)
        print(f"Found {len(docs)} documents for this KB")

if __name__ == "__main__":
    asyncio.run(debug_knowledge_service())