@echo off
setlocal enabledelayedexpansion

REM ARMv7 Docker镜像构建脚本 (Windows版本)
REM 使用方法: build-armv7.bat [版本号]

REM 默认版本号
set VERSION=%1
if "%VERSION%"=="" set VERSION=latest
set IMAGE_NAME=xianyanze/wbdxmonitor
set TAG_ARMV7=%VERSION%-armv7

echo 开始构建 ARMv7 版本的 Docker 镜像...
echo 镜像名称: %IMAGE_NAME%:%TAG_ARMV7%
echo 构建平台: linux/arm/v7
echo.

REM 检查是否启用了 Docker buildx
docker buildx version >nul 2>&1
if errorlevel 1 (
    echo 错误: Docker buildx 未安装或未启用
    echo 请运行以下命令启用 buildx:
    echo   docker buildx create --use
    pause
    exit /b 1
)

REM 构建 ARMv7 镜像
echo 正在构建 ARMv7 镜像...
docker buildx build --platform linux/arm/v7 --file Dockerfile.armv7 --tag %IMAGE_NAME%:%TAG_ARMV7% --load .

if errorlevel 1 (
    echo 构建失败!
    pause
    exit /b 1
)

echo.
echo ✅ ARMv7 镜像构建完成!
echo 镜像标签: %IMAGE_NAME%:%TAG_ARMV7%
echo.
echo 可用命令:
echo   查看镜像: docker images %IMAGE_NAME%
echo   运行容器: docker run -d -p 80:80 %IMAGE_NAME%:%TAG_ARMV7%
echo   推送镜像: docker push %IMAGE_NAME%:%TAG_ARMV7%
echo.

REM 询问是否推送到 Docker Hub
set /p PUSH_CHOICE=是否要推送镜像到 Docker Hub? (y/N): 
if /i "%PUSH_CHOICE%"=="y" (
    echo 正在推送镜像到 Docker Hub...
    docker push %IMAGE_NAME%:%TAG_ARMV7%
    if errorlevel 1 (
        echo 推送失败!
        pause
        exit /b 1
    )
    echo ✅ 镜像推送完成!
) else (
    echo 跳过推送步骤
)

echo 构建脚本执行完成!
pause