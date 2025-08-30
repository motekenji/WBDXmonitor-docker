#!/bin/bash

# WBDXmonitor 飞牛NAS 启动脚本
# 使用方法: ./start-fnnas.sh [start|stop|restart|status|logs|update]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMPOSE_FILE="$SCRIPT_DIR/docker-compose.fnnas.yml"
SERVICE_NAME="wbdxmonitor"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_blue() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

# 检查Docker和Docker Compose
check_requirements() {
    if ! command -v docker &> /dev/null; then
        log_error "Docker 未安装或不在PATH中"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose 未安装或不在PATH中"
        exit 1
    fi
    
    if [ ! -f "$COMPOSE_FILE" ]; then
        log_error "配置文件不存在: $COMPOSE_FILE"
        exit 1
    fi
}

# 创建必要的目录
setup_directories() {
    log_info "创建数据目录..."
    mkdir -p "$SCRIPT_DIR/data/config"
    mkdir -p "$SCRIPT_DIR/data/logs"
    mkdir -p "$SCRIPT_DIR/data/cache"
    
    # 设置权限
    if command -v chown &> /dev/null; then
        chown -R 1000:1000 "$SCRIPT_DIR/data/" 2>/dev/null || log_warn "无法设置目录权限，请手动设置"
    fi
    
    log_info "数据目录创建完成"
}

# 启动服务
start_service() {
    log_info "启动 WBDXmonitor 服务..."
    
    # 检查是否已经运行
    if docker-compose -f "$COMPOSE_FILE" ps | grep -q "Up"; then
        log_warn "服务已经在运行中"
        return 0
    fi
    
    # 构建并启动
    docker-compose -f "$COMPOSE_FILE" up -d --build
    
    if [ $? -eq 0 ]; then
        log_info "服务启动成功"
        log_blue "Web界面: http://localhost:18080"
        log_blue "健康检查: http://localhost:18080/health"
        
        # 等待服务启动
        log_info "等待服务完全启动..."
        sleep 10
        
        # 检查健康状态
        check_health
    else
        log_error "服务启动失败"
        exit 1
    fi
}

# 停止服务
stop_service() {
    log_info "停止 WBDXmonitor 服务..."
    docker-compose -f "$COMPOSE_FILE" down
    
    if [ $? -eq 0 ]; then
        log_info "服务停止成功"
    else
        log_error "服务停止失败"
        exit 1
    fi
}

# 重启服务
restart_service() {
    log_info "重启 WBDXmonitor 服务..."
    stop_service
    sleep 3
    start_service
}

# 查看状态
show_status() {
    log_info "WBDXmonitor 服务状态:"
    docker-compose -f "$COMPOSE_FILE" ps
    
    echo ""
    log_info "容器资源使用情况:"
    docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}" $(docker-compose -f "$COMPOSE_FILE" ps -q) 2>/dev/null || log_warn "无法获取资源使用情况"
}

# 查看日志
show_logs() {
    log_info "显示 WBDXmonitor 服务日志 (按 Ctrl+C 退出):"
    docker-compose -f "$COMPOSE_FILE" logs -f "$SERVICE_NAME"
}

# 更新服务
update_service() {
    log_info "更新 WBDXmonitor 服务..."
    
    # 停止服务
    stop_service
    
    # 重新构建镜像
    log_info "重新构建镜像..."
    docker-compose -f "$COMPOSE_FILE" build --no-cache
    
    # 启动服务
    start_service
}

# 健康检查
check_health() {
    log_info "检查服务健康状态..."
    
    for i in {1..30}; do
        if curl -f -s http://localhost:18080/health > /dev/null 2>&1; then
            log_info "服务健康检查通过 ✓"
            return 0
        fi
        
        if [ $i -eq 30 ]; then
            log_warn "健康检查超时，请检查服务状态"
            return 1
        fi
        
        echo -n "."
        sleep 2
    done
}

# 清理资源
cleanup() {
    log_info "清理 Docker 资源..."
    
    # 停止服务
    stop_service
    
    # 删除镜像
    docker-compose -f "$COMPOSE_FILE" down --rmi all --volumes --remove-orphans
    
    # 清理未使用的镜像和容器
    docker system prune -f
    
    log_info "清理完成"
}

# 显示帮助信息
show_help() {
    echo "WBDXmonitor 飞牛NAS 管理脚本"
    echo ""
    echo "使用方法: $0 [命令]"
    echo ""
    echo "可用命令:"
    echo "  start     启动服务"
    echo "  stop      停止服务"
    echo "  restart   重启服务"
    echo "  status    查看服务状态"
    echo "  logs      查看服务日志"
    echo "  update    更新服务"
    echo "  health    检查服务健康状态"
    echo "  cleanup   清理所有资源"
    echo "  help      显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 start    # 启动服务"
    echo "  $0 logs     # 查看日志"
    echo "  $0 status   # 查看状态"
}

# 主函数
main() {
    # 检查参数
    if [ $# -eq 0 ]; then
        show_help
        exit 1
    fi
    
    # 检查环境
    check_requirements
    
    # 根据参数执行相应操作
    case "$1" in
        start)
            setup_directories
            start_service
            ;;
        stop)
            stop_service
            ;;
        restart)
            restart_service
            ;;
        status)
            show_status
            ;;
        logs)
            show_logs
            ;;
        update)
            update_service
            ;;
        health)
            check_health
            ;;
        cleanup)
            cleanup
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            log_error "未知命令: $1"
            show_help
            exit 1
            ;;
    esac
}

# 执行主函数
main "$@"