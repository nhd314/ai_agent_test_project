#!/usr/bin/env python3
"""
调试用户数据
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.user_service import UserService

user_service = UserService()

print(f"Users in memory: {len(user_service.users)}")
for user in user_service.users:
    print(f"Username: {user.username}, Email: {user.email}, Password hash: {user.password}")

# 测试认证
from app.core.security import verify_password
test_hash = user_service.users[0].password if user_service.users else ""
print(f"\nTesting password 'admin123':")
print(f"Hash: {test_hash}")
print(f"Verification: {verify_password('admin123', test_hash)}")