# WBDXmonitor ARM64 部署说明

本文档介绍如何构建和部署 ARM64 架构的 WBDXmonitor Docker 镜像，适用于 Apple Silicon (M1/M2/M3) Mac、ARM64 Linux 服务器等平台。

## 📋 前置要求

1. **Docker Desktop** (支持 buildx)
2. **Docker Buildx** 插件 (Docker Desktop 通常已包含)
3. **多平台构建支持**

### 检查 Docker Buildx

```bash
# 检查 buildx 是否可用
docker buildx version

# 如果未启用，创建并使用新的 builder
docker buildx create --use
```

## 🚀 快速开始

### 方法一：使用构建脚本 (推荐)

#### Linux/macOS:
```bash
# 给脚本执行权限
chmod +x build-arm64.sh

# 构建最新版本
./build-arm64.sh

# 构建指定版本
./build-arm64.sh v1.7
```

#### Windows:
```cmd
# 构建最新版本
build-arm64.bat

# 构建指定版本
build-arm64.bat v1.7
```

### 方法二：手动构建

```bash
# 构建 ARM64 镜像
docker buildx build \
    --platform linux/arm64 \
    --file Dockerfile.arm64 \
    --tag xianyanze/wbdxmonitor:latest-arm64 \
    --load \
    .

# 推送到 Docker Hub (可选)
docker push xianyanze/wbdxmonitor:latest-arm64
```

## 🐳 部署运行

### 使用 Docker Compose (推荐)

```bash
# 启动 ARM64 版本容器
docker-compose -f docker-compose.arm64.yml up -d

# 查看运行状态
docker-compose -f docker-compose.arm64.yml ps

# 查看日志
docker-compose -f docker-compose.arm64.yml logs -f

# 停止容器
docker-compose -f docker-compose.arm64.yml down
```

### 使用 Docker 命令

```bash
# 运行 ARM64 容器
docker run -d \
    --name wbdxmonitor-arm64 \
    --platform linux/arm64 \
    -p 18080:80 \
    -v $(pwd)/log:/app/log \
    -e TZ=Asia/Shanghai \
    xianyanze/wbdxmonitor:latest-arm64
```

## 📁 文件说明

| 文件名 | 说明 |
|--------|------|
| `Dockerfile.arm64` | ARM64 架构专用 Dockerfile |
| `docker-compose.arm64.yml` | ARM64 版本的 Docker Compose 配置 |
| `build-arm64.sh` | Linux/macOS 构建脚本 |
| `build-arm64.bat` | Windows 构建脚本 |

## 🔧 配置说明

### Dockerfile.arm64 特点

- 使用 `--platform=linux/arm64` 指定构建平台
- 基于 `node:18-alpine` 和 `python:3.11-slim` ARM64 版本
- 保持与原版本相同的功能和配置

### Docker Compose 配置

- 容器名称：`wbdxmonitor-app-arm64`
- 端口映射：`18080:80`
- 日志挂载：`./log:/app/log`
- 时区设置：`Asia/Shanghai`

## 🌐 访问应用

构建并启动容器后，通过以下地址访问：

- **Web 界面**: http://localhost:18080
- **API 接口**: http://localhost:18080/api/

## 🔍 故障排除

### 1. buildx 不可用

```bash
# 安装 buildx (如果未安装)
docker buildx install

# 创建新的 builder
docker buildx create --name mybuilder --use
```

### 2. 平台不匹配警告

如果在非 ARM64 平台上运行 ARM64 镜像，可能会看到性能警告。这是正常的，Docker 会使用模拟器运行。

### 3. 构建失败

```bash
# 清理构建缓存
docker buildx prune

# 重新构建
docker buildx build --no-cache --platform linux/arm64 -f Dockerfile.arm64 -t xianyanze/wbdxmonitor:latest-arm64 --load .
```

### 4. 查看容器日志

```bash
# 查看容器日志
docker logs wbdxmonitor-app-arm64

# 实时查看日志
docker logs -f wbdxmonitor-app-arm64
```

## 📝 版本管理

建议使用以下标签规范：

- `xianyanze/wbdxmonitor:v1.7-arm64` - 特定版本的 ARM64 镜像
- `xianyanze/wbdxmonitor:latest-arm64` - 最新版本的 ARM64 镜像

## 🚀 多架构支持

如果需要同时支持 AMD64 和 ARM64，可以使用 Docker 的多架构构建：

```bash
# 构建多架构镜像
docker buildx build \
    --platform linux/amd64,linux/arm64 \
    --tag xianyanze/wbdxmonitor:v1.7-multi \
    --push \
    .
```

## 📞 技术支持

如果在 ARM64 部署过程中遇到问题，请：

1. 检查 Docker 版本和 buildx 支持
2. 确认目标平台架构
3. 查看构建和运行日志
4. 参考本文档的故障排除部分

---

**注意**: ARM64 镜像专为 ARM64 架构优化，在其他架构上运行可能会有性能影响。