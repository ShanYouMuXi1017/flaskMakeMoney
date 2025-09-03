#!/bin/bash

# Flask Vue Demo 一键启动脚本

echo "=================================="
echo "Flask Vue Demo 启动脚本"
echo "=================================="

# 检查是否在项目根目录
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "错误: 请在项目根目录下运行此脚本"
    exit 1
fi

# 启动后端服务
echo "正在启动后端服务..."
cd backend

# 检查Python环境
if ! command -v python &> /dev/null; then
    echo "错误: 未找到Python，请先安装Python 3.8+"
    exit 1
fi

# 安装Python依赖（如果需要）
if [ ! -d "venv" ]; then
    echo "创建Python虚拟环境..."
    python -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动后端服务（后台运行）
echo "启动Flask服务器..."
python run.py &
BACKEND_PID=$!

cd ..

# 启动前端服务
echo "正在启动前端服务..."
cd frontend

# 检查Node.js环境
if ! command -v node &> /dev/null; then
    echo "错误: 未找到Node.js，请先安装Node.js 16+"
    exit 1
fi

# 安装Node.js依赖（如果需要）
if [ ! -d "node_modules" ]; then
    echo "安装Node.js依赖..."
    npm install
fi

# 启动前端服务
echo "启动Vite开发服务器..."
npm run dev &
FRONTEND_PID=$!

echo "=================================="
echo "服务启动完成！"
echo "后端服务: http://localhost:5000"
echo "前端服务: http://localhost:3000"
echo "=================================="
echo "按 Ctrl+C 停止所有服务"

# 等待用户中断
trap "echo '正在停止服务...'; kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
