# WBDXmonitor 飞牛NAS部署说明

## 概述

本文档介绍如何在飞牛NAS系统中部署WBDXmonitor项目。配置文件已针对飞牛NAS的特殊环境进行优化。

## 系统要求

- 飞牛NAS系统
- Docker和Docker Compose支持
- 至少512MB可用内存
- 至少1GB可用存储空间

## 部署步骤

### 1. 准备工作

```bash
# 创建项目目录
mkdir -p /volume1/docker/wbdxmonitor
cd /volume1/docker/wbdxmonitor

# 上传项目文件到此目录
```

### 2. 创建数据目录

```bash
# 创建持久化数据目录
mkdir -p data/config
mkdir -p data/logs
mkdir -p data/cache

# 设置权限
chown -R 1000:1000 data/
```

### 3. 构建和启动服务

```bash
# 使用飞牛NAS专用配置文件
docker-compose -f docker-compose.fnnas.yml build

# 启动服务
docker-compose -f docker-compose.fnnas.yml up -d
```

### 4. 验证部署

```bash
# 检查容器状态
docker-compose -f docker-compose.fnnas.yml ps

# 查看日志
docker-compose -f docker-compose.fnnas.yml logs -f
```

## 访问应用

- Web界面：`http://飞牛NAS_IP:18080`
- 健康检查：`http://飞牛NAS_IP:18080/health`

## 配置特点

### 多架构支持
- 支持 AMD64、ARM64、ARMv7 架构
- 适配飞牛NAS的不同硬件平台

### 资源优化
- CPU限制：最大1核心，预留0.25核心
- 内存限制：最大512MB，预留128MB
- 适合NAS环境的资源配置

### 数据持久化
- 配置文件：`./data/config`
- 日志文件：`./data/logs`
- 缓存文件：`./data/cache`
- 时区同步：自动同步系统时区

### 安全配置
- 非root用户运行（UID:1000）
- 禁用新权限获取
- 网络隔离

### 日志管理
- 单个日志文件最大10MB
- 最多保留3个日志文件
- 自动轮转，节省存储空间

## 常用命令

```bash
# 启动服务
docker-compose -f docker-compose.fnnas.yml up -d

# 停止服务
docker-compose -f docker-compose.fnnas.yml down

# 重启服务
docker-compose -f docker-compose.fnnas.yml restart

# 查看日志
docker-compose -f docker-compose.fnnas.yml logs -f wbdxmonitor

# 进入容器
docker-compose -f docker-compose.fnnas.yml exec wbdxmonitor /bin/bash

# 更新镜像
docker-compose -f docker-compose.fnnas.yml pull
docker-compose -f docker-compose.fnnas.yml up -d
```

## 故障排除

### 1. 容器无法启动
- 检查端口18080是否被占用
- 确认数据目录权限正确
- 查看容器日志排查错误

### 2. 无法访问Web界面
- 确认防火墙设置
- 检查端口映射配置
- 验证容器健康状态

### 3. 性能问题
- 调整资源限制配置
- 监控CPU和内存使用情况
- 清理日志和缓存文件

## 配置文件说明

主要配置文件：`docker-compose.fnnas.yml`

关键配置项：
- `ports`: 端口映射，默认18080
- `volumes`: 数据持久化目录
- `deploy.resources`: 资源限制
- `healthcheck`: 健康检查配置
- `logging`: 日志配置

## 注意事项

1. **端口选择**：使用18080端口避免与系统服务冲突
2. **权限管理**：确保数据目录权限正确设置
3. **资源监控**：定期检查资源使用情况
4. **备份策略**：定期备份配置和日志数据
5. **更新维护**：定期更新镜像和检查安全补丁

## 技术支持

如遇到问题，请：
1. 查看容器日志
2. 检查系统资源使用情况
3. 确认网络连接状态
4. 参考官方文档或社区支持