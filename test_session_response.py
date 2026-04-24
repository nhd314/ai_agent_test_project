#!/usr/bin/env python3
"""测试 session 接口返回的 JSON 格式"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from app.models.chat import ChatSession
from datetime import datetime
import uuid

# 创建一个测试 session
test_session = ChatSession(
    id="90b81e1b-edd7-48c9-b950-5721b6fbfad0",
    title="Chat with 测试",
    agent_id="0cf9541f-251b-4774-b423-9eb059059042",
    user_id="c757a11a-4fa0-4435-8080-fab4662096bb",
    messages=[],
    created_at=datetime.fromisoformat("2026-04-23T10:41:38.693462"),
    updated_at=datetime.fromisoformat("2026-04-23T10:41:38.693462")
)

# 转换为字典看看格式
session_dict = test_session.model_dump()
print("Session JSON 格式：")
import json
print(json.dumps(session_dict, indent=2, ensure_ascii=False, default=str))