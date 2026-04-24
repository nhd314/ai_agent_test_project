#!/usr/bin/env python3
"""
初始化默认用户
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.user_service import UserService
import asyncio

async def main():
    user_service = UserService()

    # 检查是否已存在 admin 用户
    admin = await user_service.get_user_by_username("admin")
    if not admin:
        print("Creating admin user...")
        from app.models.user import UserCreate
        default_user = UserCreate(
            email="admin@example.com",
            username="admin",
            password="admin123"
        )
        await user_service.create_user(default_user)
        print("Admin user created successfully!")
    else:
        print("Admin user already exists")

if __name__ == "__main__":
    asyncio.run(main())