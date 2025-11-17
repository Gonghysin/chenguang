#!/bin/bash
#
# 晨光打卡系统 - 停止服务脚本
# 用途：优雅停止实时监听服务
# 使用：./stop_realtime.sh
#

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 配置
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_FILE="$SCRIPT_DIR/realtime.pid"

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

echo ""
echo "=========================================="
echo "   停止晨光打卡实时监听服务"
echo "=========================================="
echo ""

# 检查PID文件是否存在
if [ ! -f "$PID_FILE" ]; then
    print_error "未找到PID文件，服务可能未运行"
    echo ""
    echo "提示：可以使用以下命令手动查找并停止进程："
    echo "  ps aux | grep 'main.py --realtime'"
    echo "  kill <PID>"
    echo ""
    exit 1
fi

# 读取PID
PID=$(cat "$PID_FILE")

# 检查进程是否存在
if ! ps -p "$PID" > /dev/null 2>&1; then
    print_error "进程 $PID 不存在（可能已经停止）"
    print_info "清理PID文件..."
    rm -f "$PID_FILE"
    exit 1
fi

# 显示进程信息
print_info "找到运行中的服务 (PID: $PID)"
ps -p "$PID" -o pid,user,%cpu,%mem,etime,cmd

echo ""
print_info "正在停止服务..."

# 发送SIGTERM信号（优雅停止）
kill -TERM "$PID" 2>/dev/null

# 等待进程退出（最多等待10秒）
TIMEOUT=10
COUNTER=0
while ps -p "$PID" > /dev/null 2>&1; do
    sleep 1
    COUNTER=$((COUNTER + 1))
    
    if [ $COUNTER -ge $TIMEOUT ]; then
        print_error "进程未在${TIMEOUT}秒内停止，强制终止..."
        kill -KILL "$PID" 2>/dev/null
        sleep 1
        break
    fi
    
    echo -n "."
done

echo ""

# 再次检查进程是否已停止
if ps -p "$PID" > /dev/null 2>&1; then
    print_error "无法停止进程 $PID"
    exit 1
else
    print_success "服务已成功停止"
    rm -f "$PID_FILE"
    
    echo ""
    echo "=========================================="
    echo "  停止完成"
    echo "=========================================="
    echo ""
    echo "如需重新启动服务，请运行："
    echo "  ./start_realtime.sh"
    echo ""
fi

