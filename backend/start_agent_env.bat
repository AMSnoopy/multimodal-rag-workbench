@echo off
REM 使用 conda agent 环境启动后端服务

echo ========================================
echo 启动多模态 RAG 后端服务 (conda agent 环境)
echo ========================================
echo.

REM 检查 conda 是否可用
where conda >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到 conda，请先安装 Anaconda
    pause
    exit /b 1
)

echo [1/3] 激活 conda agent 环境...
call conda activate agent

echo [2/3] 进入后端目录...
cd /d "%~dp0"

echo [3/3] 启动后端服务...
echo.
python -m uvicorn main:app --host localhost --port 8000 --reload

pause
