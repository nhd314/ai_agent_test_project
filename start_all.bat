@echo off
echo ========================================
echo    启动智能体平台
echo ========================================
echo.
echo 正在启动后端服务...
start "Backend" cmd /k "cd D:\cursorProject\backend && python start.py"

echo.
echo 等待后端启动...
timeout /t 5 /nobreak >nul

echo.
echo 正在启动前端服务...
start "Frontend" cmd /k "cd D:\cursorProject\frontend && npm run dev"

echo.
echo ========================================
echo    服务已启动
echo ========================================
echo.
echo 后端地址: http://localhost:8000
echo 前端地址: http://localhost:3000
echo API文档: http://localhost:8000/docs
echo.
echo 按任意键关闭此窗口...
pause >nul