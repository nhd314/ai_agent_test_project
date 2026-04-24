#!/usr/bin/env python3
"""
初始化默认知识库
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from app.services.knowledge_service import get_knowledge_service
import asyncio

async def main():
    service = get_knowledge_service()

    # 创建默认知识库
    default_kbs = [
        {
            "name": "技术文档",
            "description": "存储技术相关文档"
        },
        {
            "name": "产品资料",
            "description": "存储产品相关资料"
        },
        {
            "name": "用户手册",
            "description": "存储用户使用手册"
        }
    ]

    for kb_data in default_kbs:
        # 检查是否已存在
        existing = await service.get_knowledge_base_by_name(kb_data["name"])
        if not existing:
            print(f"Creating knowledge base: {kb_data['name']}")
            kb = await service.create_knowledge_base(kb_data["name"], kb_data["description"])
            print(f"Created KB: {kb.id} - {kb.name}")
        else:
            print(f"Knowledge base already exists: {kb_data['name']}")

if __name__ == "__main__":
    asyncio.run(main())