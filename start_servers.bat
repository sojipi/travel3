@echo off
echo 启动后端服务...
start /B cmd /k "cd backend && python app.py"

echo 等待后端服务启动...
timeout /t 5 /nobreak >nul

echo 启动前端服务...
start /B cmd /k "cd frontend && npm run dev"

echo 服务启动完成！
echo 前端地址: http://localhost:5173/
echo 后端地址: http://localhost:5000/
pause