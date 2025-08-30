@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

REM WBDXmonitor 飞牛NAS Windows 启动脚本
REM 使用方法: start-fnnas.bat [start|stop|restart|status|logs|update]

set "SCRIPT_DIR=%~dp0"
set "COMPOSE_FILE=%SCRIPT_DIR%docker-compose.fnnas.yml"
set "SERVICE_NAME=wbdxmonitor"

REM 颜色定义 (Windows 10+ 支持 ANSI 颜色)
set "RED=[31m"
set "GREEN=[32m"
set "YELLOW=[33m"
set "BLUE=[34m"
set "NC=[0m"

REM 日志函数
:log_info
echo %GREEN%[INFO]%NC% %~1
goto :eof

:log_warn
echo %YELLOW%[WARN]%NC% %~1
goto :eof

:log_error
echo %RED%[ERROR]%NC% %~1
goto :eof

:log_blue
echo %BLUE%[INFO]%NC% %~1
goto :eof

REM 检查Docker和Docker Compose
:check_requirements
docker --version >nul 2>&1
if errorlevel 1 (
    call :log_error "Docker 未安装或不在PATH中"
    exit /b 1
)

docker-compose --version >nul 2>&1
if errorlevel 1 (
    call :log_error "Docker Compose 未安装或不在PATH中"
    exit /b 1
)

if not exist "%COMPOSE_FILE%" (
    call :log_error "配置文件不存在: %COMPOSE_FILE%"
    exit /b 1
)
goto :eof

REM 创建必要的目录
:setup_directories
call :log_info "创建数据目录..."
if not exist "%SCRIPT_DIR%data\config" mkdir "%SCRIPT_DIR%data\config"
if not exist "%SCRIPT_DIR%data\logs" mkdir "%SCRIPT_DIR%data\logs"
if not exist "%SCRIPT_DIR%data\cache" mkdir "%SCRIPT_DIR%data\cache"
call :log_info "数据目录创建完成"
goto :eof

REM 启动服务
:start_service
call :log_info "启动 WBDXmonitor 服务..."

REM 检查是否已经运行
docker-compose -f "%COMPOSE_FILE%" ps | findstr "Up" >nul 2>&1
if not errorlevel 1 (
    call :log_warn "服务已经在运行中"
    goto :eof
)

REM 构建并启动
docker-compose -f "%COMPOSE_FILE%" up -d --build

if not errorlevel 1 (
    call :log_info "服务启动成功"
    call :log_blue "Web界面: http://localhost:18080"
    call :log_blue "健康检查: http://localhost:18080/health"
    
    REM 等待服务启动
    call :log_info "等待服务完全启动..."
    timeout /t 10 /nobreak >nul
    
    REM 检查健康状态
    call :check_health
) else (
    call :log_error "服务启动失败"
    exit /b 1
)
goto :eof

REM 停止服务
:stop_service
call :log_info "停止 WBDXmonitor 服务..."
docker-compose -f "%COMPOSE_FILE%" down

if not errorlevel 1 (
    call :log_info "服务停止成功"
) else (
    call :log_error "服务停止失败"
    exit /b 1
)
goto :eof

REM 重启服务
:restart_service
call :log_info "重启 WBDXmonitor 服务..."
call :stop_service
timeout /t 3 /nobreak >nul
call :start_service
goto :eof

REM 查看状态
:show_status
call :log_info "WBDXmonitor 服务状态:"
docker-compose -f "%COMPOSE_FILE%" ps

echo.
call :log_info "容器资源使用情况:"
for /f "tokens=*" %%i in ('docker-compose -f "%COMPOSE_FILE%" ps -q 2^>nul') do (
    docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}" %%i 2>nul
)
goto :eof

REM 查看日志
:show_logs
call :log_info "显示 WBDXmonitor 服务日志 (按 Ctrl+C 退出):"
docker-compose -f "%COMPOSE_FILE%" logs -f "%SERVICE_NAME%"
goto :eof

REM 更新服务
:update_service
call :log_info "更新 WBDXmonitor 服务..."

REM 停止服务
call :stop_service

REM 重新构建镜像
call :log_info "重新构建镜像..."
docker-compose -f "%COMPOSE_FILE%" build --no-cache

REM 启动服务
call :start_service
goto :eof

REM 健康检查
:check_health
call :log_info "检查服务健康状态..."

set /a "count=0"
:health_loop
set /a "count+=1"

REM 使用PowerShell进行HTTP请求检查
powershell -Command "try { Invoke-WebRequest -Uri 'http://localhost:18080/health' -UseBasicParsing -TimeoutSec 5 | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1

if not errorlevel 1 (
    call :log_info "服务健康检查通过 ✓"
    goto :eof
)

if !count! geq 30 (
    call :log_warn "健康检查超时，请检查服务状态"
    goto :eof
)

echo|set /p="."
timeout /t 2 /nobreak >nul
goto :health_loop

REM 清理资源
:cleanup
call :log_info "清理 Docker 资源..."

REM 停止服务
call :stop_service

REM 删除镜像
docker-compose -f "%COMPOSE_FILE%" down --rmi all --volumes --remove-orphans

REM 清理未使用的镜像和容器
docker system prune -f

call :log_info "清理完成"
goto :eof

REM 显示帮助信息
:show_help
echo WBDXmonitor 飞牛NAS Windows 管理脚本
echo.
echo 使用方法: %~nx0 [命令]
echo.
echo 可用命令:
echo   start     启动服务
echo   stop      停止服务
echo   restart   重启服务
echo   status    查看服务状态
echo   logs      查看服务日志
echo   update    更新服务
echo   health    检查服务健康状态
echo   cleanup   清理所有资源
echo   help      显示此帮助信息
echo.
echo 示例:
echo   %~nx0 start    # 启动服务
echo   %~nx0 logs     # 查看日志
echo   %~nx0 status   # 查看状态
goto :eof

REM 主函数
:main
REM 检查参数
if "%~1"=="" (
    call :show_help
    exit /b 1
)

REM 检查环境
call :check_requirements
if errorlevel 1 exit /b 1

REM 根据参数执行相应操作
if /i "%~1"=="start" (
    call :setup_directories
    call :start_service
) else if /i "%~1"=="stop" (
    call :stop_service
) else if /i "%~1"=="restart" (
    call :restart_service
) else if /i "%~1"=="status" (
    call :show_status
) else if /i "%~1"=="logs" (
    call :show_logs
) else if /i "%~1"=="update" (
    call :update_service
) else if /i "%~1"=="health" (
    call :check_health
) else if /i "%~1"=="cleanup" (
    call :cleanup
) else if /i "%~1"=="help" (
    call :show_help
) else if /i "%~1"=="--help" (
    call :show_help
) else if /i "%~1"=="-h" (
    call :show_help
) else (
    call :log_error "未知命令: %~1"
    call :show_help
    exit /b 1
)

goto :eof

REM 执行主函数
call :main %*