@echo off
echo ========================================
echo    测试 API 连接
echo ========================================
echo.

echo 1. 检查后端健康状态...
curl http://localhost:8000/health
echo.
echo.

echo 2. 尝试注册用户...
curl -X POST http://localhost:8000/api/auth/register ^
  -H "Content-Type: application/json" ^
  -d '{"username": "testuser", "email": "test@example.com", "password": "test123"}'
echo.
echo.

echo 3. 尝试登录...
curl -X POST http://localhost:8000/api/auth/login ^
  -H "Content-Type: application/x-www-form-urlencoded" ^
  -d "username=testuser&password=test123"
echo.
echo.

echo 测试完成！
pause