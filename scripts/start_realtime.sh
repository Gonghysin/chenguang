#!/bin/bash
#
# 晨光打卡系统 - 一键启动脚本
# 用途：在服务器上启动实时监听服务
# 作者：晨光打卡自动化系统
# 使用：chmod +x start_realtime.sh && ./start_realtime.sh
#

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_CMD="python3"
VENV_DIR="$SCRIPT_DIR/venv"
PID_FILE="$SCRIPT_DIR/realtime.pid"
LOG_FILE="$SCRIPT_DIR/realtime.log"
POLL_INTERVAL=30  # 检查新记录的间隔（秒）

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 打印欢迎信息
print_welcome() {
    echo ""
    echo "=========================================="
    echo "   晨光打卡系统 - 实时监听服务"
    echo "=========================================="
    echo "启动时间: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "工作目录: $SCRIPT_DIR"
    echo "日志文件: $LOG_FILE"
    echo "=========================================="
    echo ""
}

# 检查是否已经在运行
check_running() {
    if [ -f "$PID_FILE" ]; then
        OLD_PID=$(cat "$PID_FILE")
        if ps -p "$OLD_PID" > /dev/null 2>&1; then
            print_warning "服务已在运行中 (PID: $OLD_PID)"
            echo ""
            echo "如需重启，请先运行: ./stop_realtime.sh"
            echo "查看日志: tail -f $LOG_FILE"
            echo ""
            exit 1
        else
            print_warning "发现残留的PID文件，正在清理..."
            rm -f "$PID_FILE"
        fi
    fi
}

# 检查Python环境
check_python() {
    print_info "检查Python环境..."
    
    # 检查Python是否安装
    if ! command -v $PYTHON_CMD &> /dev/null; then
        print_error "未找到 $PYTHON_CMD，请先安装Python 3"
        exit 1
    fi
    
    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
    print_success "Python版本: $PYTHON_VERSION"
    
    # 检查是否存在虚拟环境
    if [ -d "$VENV_DIR" ]; then
        print_info "发现虚拟环境，将使用: $VENV_DIR"
        PYTHON_CMD="$VENV_DIR/bin/python"
    fi
}

# 检查依赖
check_dependencies() {
    print_info "检查依赖包..."
    
    # 检查requirements.txt
    if [ ! -f "$SCRIPT_DIR/requirements.txt" ]; then
        print_error "未找到 requirements.txt 文件"
        exit 1
    fi
    
    # 尝试导入必需的包
    $PYTHON_CMD -c "import requests; import apscheduler" 2>/dev/null
    if [ $? -ne 0 ]; then
        print_warning "缺少依赖包，正在安装..."
        $PYTHON_CMD -m pip install -r "$SCRIPT_DIR/requirements.txt" --quiet
        if [ $? -eq 0 ]; then
            print_success "依赖包安装完成"
        else
            print_error "依赖包安装失败，请手动运行: pip install -r requirements.txt"
            exit 1
        fi
    else
        print_success "依赖包检查通过"
    fi
}

# 检查配置文件
check_config() {
    print_info "检查配置文件..."
    
    if [ ! -f "$SCRIPT_DIR/config.py" ]; then
        print_error "未找到 config.py 文件"
        exit 1
    fi
    
    # 检查关键配置
    $PYTHON_CMD -c "import config; assert config.FEISHU_APP_ID and config.FEISHU_APP_SECRET" 2>/dev/null
    if [ $? -ne 0 ]; then
        print_error "配置文件不完整，请检查 FEISHU_APP_ID 和 FEISHU_APP_SECRET"
        exit 1
    fi
    
    print_success "配置文件检查通过"
}

# 启动服务
start_service() {
    print_info "正在启动实时监听服务..."
    
    # 切换到脚本目录
    cd "$SCRIPT_DIR" || exit 1
    
    # 启动主程序（后台运行）
    nohup $PYTHON_CMD main.py --realtime --poll-interval $POLL_INTERVAL > "$LOG_FILE" 2>&1 &
    
    # 保存PID
    NEW_PID=$!
    echo $NEW_PID > "$PID_FILE"
    
    # 等待几秒，检查是否启动成功
    sleep 3
    
    if ps -p "$NEW_PID" > /dev/null 2>&1; then
        print_success "服务启动成功！"
        echo ""
        echo "=========================================="
        echo "  服务信息"
        echo "=========================================="
        echo "PID: $NEW_PID"
        echo "日志: $LOG_FILE"
        echo "检查间隔: ${POLL_INTERVAL}秒"
        echo "=========================================="
        echo ""
        echo "常用命令："
        echo "  查看日志: tail -f $LOG_FILE"
        echo "  查看处理历史: tail -f $SCRIPT_DIR/process_history.log"
        echo "  停止服务: ./stop_realtime.sh"
        echo "  查看状态: ps -p $NEW_PID"
        echo ""
        
        # 显示最新日志
        print_info "显示最新日志（5行）："
        echo "----------------------------------------"
        tail -5 "$LOG_FILE" 2>/dev/null || echo "暂无日志"
        echo "----------------------------------------"
        echo ""
        
        print_success "部署完成！服务正在后台运行..."
    else
        print_error "服务启动失败，请查看日志: $LOG_FILE"
        rm -f "$PID_FILE"
        exit 1
    fi
}

# 主函数
main() {
    print_welcome
    check_running
    check_python
    check_dependencies
    check_config
    start_service
}

# 执行主函数
main

