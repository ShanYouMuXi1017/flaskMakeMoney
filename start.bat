@echo off
chcp 65001 >nul

echo ==================================
echo Flask Vue Demo 启动脚本
echo ==================================

REM 检查是否在项目根目录
if not exist "backend" (
    echo 错误: 请在项目根目录下运行此脚本
    pause
    exit /b 1
)

if not exist "frontend" (
    echo 错误: 请在项目根目录下运行此脚本
    pause
    exit /b 1
)

REM 启动后端服务
echo 正在启动后端服务...
cd backend

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 创建虚拟环境（如果不存在）
if not exist "venv" (
    echo 创建Python虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 安装依赖
echo 安装Python依赖...
pip install -r requirements.txt

REM 启动后端服务
echo 启动Flask服务器...
start "Flask Backend" cmd /k "python run.py"

cd ..

REM 启动前端服务
echo 正在启动前端服务...
cd frontend

REM 检查Node.js环境
node --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Node.js，请先安装Node.js 16+
    pause
    exit /b 1
)

REM 安装Node.js依赖（如果需要）
if not exist "node_modules" (
    echo 安装Node.js依赖...
    npm install
)

REM 启动前端服务
echo 启动Vite开发服务器...
start "Vue Frontend" cmd /k "npm run dev"

echo ==================================
echo 服务启动完成！
echo 后端服务: http://localhost:5000
echo 前端服务: http://localhost:3000
echo ==================================
echo 请在新打开的窗口中查看服务状态
pause
