# WBDXmonitor Docker 部署说明

## 前提条件

确保您的系统已安装 Docker 和 Docker Compose：
- Docker: https://docs.docker.com/get-docker/
- Docker Compose: https://docs.docker.com/compose/install/

## 快速启动

1. **克隆或下载项目到本地**

2. **进入项目根目录**
   ```bash
   cd WBDXmonitor-main
   ```

3. **构建并启动服务**
   ```bash
   docker-compose up -d
   ```

4. **访问应用**
   - 前端界面: http://localhost:5506
   - 后端API: 仅在内部网络中运行，通过前端代理访问

## 详细说明

### 服务架构

- **frontend**: React前端应用，运行在Nginx容器中，映射到主机端口5506
- **backend**: Flask后端应用，运行在Python容器中，仅在内部网络中运行，通过前端Nginx代理访问

### 数据持久化

- 配置文件: `./backend/config.json` 映射到容器内
- 日志文件: `./backend/log` 目录映射到容器内

### 常用命令

```bash
# 启动服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down

# 重新构建并启动
docker-compose up -d --build

# 进入后端容器
docker-compose exec backend bash

# 进入前端容器
docker-compose exec frontend sh
```

### 配置修改

如需修改配置，请编辑 `backend/config.json` 文件，然后重启后端服务：

```bash
docker-compose restart backend
```

### 故障排除

1. **端口冲突**: 如果5506端口被占用，请修改 `docker-compose.yml` 中的前端端口映射
2. **权限问题**: 确保当前用户有权限访问Docker
3. **网络问题**: 检查防火墙设置，确保容器间可以正常通信

### 生产环境部署建议

1. 使用环境变量管理敏感配置
2. 配置SSL证书
3. 设置适当的资源限制
4. 配置日志轮转
5. 设置健康检查

## 注意事项

- 首次启动可能需要较长时间来下载基础镜像和安装依赖
- 确保 `backend/config.json` 文件存在且格式正确
- 日志文件会持久化保存在本地 `backend/log` 目录中