#!/usr/bin/env python3
"""
Test knowledge base API
"""

import sys
import os
sys.path.append('backend')

import asyncio
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_knowledge_bases():
    print("=== Testing Knowledge Base API ===")

    # 获取所有知识库
    print("\n1. Getting all knowledge bases...")
    response = client.get("/api/knowledge-bases/")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        kbs = response.json()
        print(f"Found {len(kbs)} knowledge bases:")
        for kb in kbs:
            print(f"  - {kb['id']}: {kb['name']} ({kb['document_count']} docs)")
    else:
        print(f"Error: {response.text}")

    # 获取第一个知识库的文档
    if response.status_code == 200 and len(response.json()) > 0:
        kb_id = response.json()[0]['id']
        print(f"\n2. Getting documents for KB {kb_id}...")
        docs_response = client.get(f"/api/knowledge-bases/{kb_id}/documents")
        print(f"Status: {docs_response.status_code}")
        if docs_response.status_code == 200:
            docs = docs_response.json()
            print(f"Found {len(docs)} documents:")
            for doc in docs:
                print(f"  - {doc['id']}: {doc['filename']} ({doc['file_type']})")
        else:
            print(f"Error: {docs_response.text}")

if __name__ == "__main__":
    test_knowledge_bases()