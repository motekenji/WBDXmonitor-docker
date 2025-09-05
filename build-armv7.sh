#!/bin/bash

# ARMv7 Docker镜像构建脚本
# 使用方法: ./build-armv7.sh [版本号]

set -e

# 默认版本号
VERSION=${1:-"latest"}
IMAGE_NAME="xianyanze/wbdxmonitor"
TAG_ARMV7="${VERSION}-armv7"

echo "开始构建 ARMv7 版本的 Docker 镜像..."
echo "镜像名称: ${IMAGE_NAME}:${TAG_ARMV7}"
echo "构建平台: linux/arm/v7"
echo ""

# 检查是否启用了 Docker buildx
if ! docker buildx version > /dev/null 2>&1; then
    echo "错误: Docker buildx 未安装或未启用"
    echo "请运行以下命令启用 buildx:"
    echo "  docker buildx create --use"
    exit 1
fi

# 构建 ARMv7 镜像
echo "正在构建 ARMv7 镜像..."
docker buildx build \
    --platform linux/arm/v7 \
    --file Dockerfile.armv7 \
    --tag ${IMAGE_NAME}:${TAG_ARMV7} \
    --load \
    .

echo ""
echo "✅ ARMv7 镜像构建完成!"
echo "镜像标签: ${IMAGE_NAME}:${TAG_ARMV7}"
echo ""
echo "可用命令:"
echo "  查看镜像: docker images ${IMAGE_NAME}"
echo "  运行容器: docker run -d -p 80:80 ${IMAGE_NAME}:${TAG_ARMV7}"
echo "  推送镜像: docker push ${IMAGE_NAME}:${TAG_ARMV7}"
echo ""

# 询问是否推送到 Docker Hub
read -p "是否要推送镜像到 Docker Hub? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "正在推送镜像到 Docker Hub..."
    docker push ${IMAGE_NAME}:${TAG_ARMV7}
    echo "✅ 镜像推送完成!"
else
    echo "跳过推送步骤"
fi

echo "构建脚本执行完成!"