from typing import Optional, List
import uuid
from datetime import datetime
from app.models.user import User, UserCreate
from app.core.security import get_password_hash, verify_password

class UserService:
    def __init__(self):
        self.users: List[User] = []
        # 同步初始化默认用户
        self._init_default_user()

    def _init_default_user(self):
        """同步初始化默认用户"""
        try:
            from app.models.user import UserCreate
            default_user = UserCreate(
                email="admin@example.com",
                username="admin",
                password="admin123"
            )
            # 直接创建用户，避免异步问题
            import uuid
            from datetime import datetime
            from app.core.security import get_password_hash

            user = User(
                id=str(uuid.uuid4()),
                email=default_user.email,
                username=default_user.username,
                password=get_password_hash(default_user.password),
                created_at=datetime.utcnow(),
                is_active=True
            )
            self.users.append(user)
        except Exception as e:
            print(f"Failed to initialize default user: {e}")

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """通过邮箱获取用户"""
        for user in self.users:
            if user.email == email:
                return user
        return None

    async def get_user_by_username(self, username: str) -> Optional[User]:
        """通过用户名获取用户"""
        for user in self.users:
            if user.username == username:
                return user
        return None

    async def create_user(self, user_data: UserCreate) -> User:
        """创建用户"""
        user = User(
            id=str(uuid.uuid4()),
            email=user_data.email,
            username=user_data.username,
            password=get_password_hash(user_data.password),  # 密码哈希
            created_at=datetime.utcnow(),
            is_active=True
        )
        self.users.append(user)
        return user

    async def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """验证用户"""
        user = await self.get_user_by_username(username)
        if not user:
            return None
        if not verify_password(password, user.password):
            return None
        return user