#!/bin/bash

# 船舶组立目标检测平台 - 一键启动脚本 (Linux/Mac)

echo "============================================================"
echo "船舶组立目标检测平台 - 一键启动脚本"
echo "============================================================"
echo ""

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未找到Python，请先安装Python 3.8+"
    exit 1
fi

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "[1/4] 启动 REST API 服务..."
python3 api/rest_api.py --port 8000 > logs/rest_api.log 2>&1 &
REST_PID=$!
echo "REST API PID: $REST_PID"
sleep 2

echo "[2/4] 启动 WebSocket API 服务..."
python3 api/websocket_api.py --port 8001 > logs/websocket_api.log 2>&1 &
WS_PID=$!
echo "WebSocket API PID: $WS_PID"
sleep 2

echo "[3/4] 启动 Web 前端服务..."
python3 web/server.py --port 8080 > logs/web_server.log 2>&1 &
WEB_PID=$!
echo "Web Server PID: $WEB_PID"
sleep 2

echo "[4/4] 打开浏览器..."
if command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:8080
elif command -v open &> /dev/null; then
    open http://localhost:8080
fi

echo ""
echo "============================================================"
echo "✓ 所有服务已启动！"
echo "============================================================"
echo ""
echo "服务地址:"
echo "  - Web前端:     http://localhost:8080"
echo "  - REST API:    http://localhost:8000"
echo "  - WebSocket:   ws://localhost:8001"
echo ""
echo "进程ID:"
echo "  - REST API:    $REST_PID"
echo "  - WebSocket:   $WS_PID"
echo "  - Web Server:  $WEB_PID"
echo ""
echo "停止所有服务:"
echo "  kill $REST_PID $WS_PID $WEB_PID"
echo ""
echo "查看日志:"
echo "  tail -f logs/*.log"
echo "============================================================"

# 保存PID到文件
mkdir -p logs
echo "$REST_PID $WS_PID $WEB_PID" > logs/pids.txt

# 等待用户输入
echo ""
read -p "按Enter键停止所有服务..."

# 停止服务
echo "正在停止服务..."
kill $REST_PID $WS_PID $WEB_PID 2>/dev/null
rm logs/pids.txt
echo "所有服务已停止"
