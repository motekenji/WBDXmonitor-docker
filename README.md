# WBDXmonitor - 社交媒体监控系统

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-支持-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-GPL%20v2-red.svg)](LICENSE)
[![Multi-Platform](https://img.shields.io/badge/Platform-AMD64%20%7C%20ARM64-green.svg)](https://github.com/)

> 🚀 一个功能强大的社交媒体实时监控系统，支持微博、B站、抖音、小红书等平台的动态监控，并通过钉钉机器人实时推送通知。

## ✨ 功能特性

- 🔍 **多平台监控**：支持微博、B站、抖音、小红书四大主流社交媒体平台
- 📱 **实时通知**：通过钉钉机器人实时推送动态更新
- 🌐 **Web管理界面**：现代化的React前端界面，支持可视化配置和监控
- 🐳 **Docker部署**：支持Docker容器化部署，一键启动
- 🏗️ **多架构支持**：同时支持AMD64和ARM64架构
- ⚙️ **灵活配置**：支持自定义监控频率、关键词过滤等
- 📊 **监控状态**：实时查看监控状态和运行日志
- 🔄 **自动重启**：支持监控服务的启动、停止和重启

## 🖼️ 界面预览

### Web管理界面
![Web界面](assets/image-20241129134540933.png)

### 监控状态页面
![监控状态](assets/image-20241129134645936.png)

### 钉钉通知效果
![钉钉通知](assets/image-20241129134229907.png)

## 🚀 快速开始

### 方式一：Docker部署（推荐）

#### 1. 拉取镜像
```bash
# AMD64架构
docker pull xianyanze/wbdxmonitor:latest

# ARM64架构（如Apple Silicon Mac、树莓派等）
docker pull xianyanze/wbdxmonitor:latest-arm64
```

#### 2. 使用Docker Compose部署
```bash
# 克隆项目
git clone https://github.com/your-username/WBDXmonitor.git
cd WBDXmonitor

# 启动服务
docker-compose -f docker-compose.pull.yml up -d
```

#### 3. 访问应用
打开浏览器访问：http://localhost:18080

### 方式二：源码部署

#### 1. 环境准备
```bash
# 克隆项目
git clone https://github.com/your-username/WBDXmonitor.git
cd WBDXmonitor

# 安装Python依赖
cd backend
pip install -r requirements.txt

# 安装前端依赖
cd ../frontend
npm install
npm run build
```

#### 2. 启动服务
```bash
# 启动后端服务
cd backend
python app.py

# 前端已构建，通过后端静态文件服务访问
```

## ⚙️ 配置说明

### 钉钉机器人配置

1. **创建钉钉机器人**：
   - 在钉钉群中添加自定义机器人
   - 安全设置选择"自定义关键词"，设置关键词为"监控"或其他
   - 复制生成的Webhook地址

2. **配置机器人信息**：
   - 在Web界面的"钉钉配置"页面填入Webhook地址
   - 如使用加签，请同时填入Secret
   - 确保关键词与设置的一致

### 平台账号配置

在Web界面的"平台管理"页面可以添加和管理要监控的账号：

- **微博**：输入用户ID或用户名
- **B站**：输入UP主的UID
- **抖音**：输入用户的抖音号
- **小红书**：输入用户ID

## 📁 项目结构

```
WBDXmonitor/
├── backend/                 # 后端服务
│   ├── app.py              # Flask应用入口
│   ├── monitor_service.py  # 监控服务核心
│   ├── routes/             # API路由
│   ├── *monitor.py         # 各平台监控模块
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端界面
│   ├── src/               # React源码
│   ├── package.json       # Node.js依赖
│   └── vite.config.ts     # Vite配置
├── docker-compose.yml     # Docker Compose配置
├── Dockerfile            # Docker镜像构建
├── Dockerfile.arm64      # ARM64架构镜像构建
└── README.md            # 项目说明
```

## 🔧 高级配置

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `FLASK_PORT` | 后端服务端口 | 5000 |
| `MONITOR_INTERVAL` | 监控间隔（秒） | 300 |
| `TZ` | 时区设置 | Asia/Shanghai |

### 自定义配置文件

可以通过挂载配置文件的方式自定义配置：

```bash
docker run -d \
  -p 18080:80 \
  -v /path/to/config.json:/app/backend/config.json \
  -v /path/to/logs:/app/backend/log \
  xianyanze/wbdxmonitor:latest
```

## 📊 API文档

### 监控管理
- `GET /api/monitor/status` - 获取监控状态
- `POST /api/monitor/start` - 启动监控
- `POST /api/monitor/stop` - 停止监控

### 平台管理
- `GET /api/platforms` - 获取平台列表
- `POST /api/platforms` - 添加监控账号
- `DELETE /api/platforms/{id}` - 删除监控账号

### 钉钉配置
- `GET /api/dingtalk/config` - 获取钉钉配置
- `POST /api/dingtalk/config` - 更新钉钉配置
- `POST /api/dingtalk/test` - 测试钉钉通知

## 🐳 Docker镜像

### 可用标签

| 标签 | 架构 | 大小 | 说明 |
|------|------|------|------|
| `latest` | AMD64 | ~553MB | 最新版本（AMD64） |
| `latest-arm64` | ARM64 | ~134MB | 最新版本（ARM64） |
| `v1.7` | AMD64 | ~553MB | 稳定版本（AMD64） |
| `v1.7-arm64` | ARM64 | ~134MB | 稳定版本（ARM64） |

### 构建镜像

```bash
# AMD64架构
docker build -t wbdxmonitor:latest .

# ARM64架构
docker build -f Dockerfile.arm64 -t wbdxmonitor:arm64 .

# 多架构构建
docker buildx build --platform linux/amd64,linux/arm64 -t wbdxmonitor:multi .
```

## 🔍 故障排除

### 常见问题

1. **容器启动失败**
   - 检查端口是否被占用
   - 确认Docker服务正常运行
   - 查看容器日志：`docker logs <container_id>`

2. **监控不工作**
   - 检查网络连接
   - 确认账号配置正确
   - 查看监控日志

3. **钉钉通知失败**
   - 验证Webhook地址正确性
   - 检查关键词设置
   - 测试机器人连通性

### 日志查看

```bash
# 查看容器日志
docker logs -f wbdxmonitor-app

# 查看监控日志
docker exec wbdxmonitor-app tail -f /app/backend/log/monitor.log
```

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork本项目
2. 创建特性分支：`git checkout -b feature/AmazingFeature`
3. 提交更改：`git commit -m 'Add some AmazingFeature'`
4. 推送分支：`git push origin feature/AmazingFeature`
5. 提交Pull Request

## 📄 许可证

本项目采用GPL v2许可证 - 查看[LICENSE](LICENSE)文件了解详情

## 🙏 致谢

- 感谢所有贡献者的支持
- 特别感谢开源社区提供的优秀工具和库

## 📞 联系方式

- 项目主页：https://github.com/your-username/WBDXmonitor
- 问题反馈：https://github.com/your-username/WBDXmonitor/issues
- 博客文章：https://www.blain.top/p/wbdxmonitor/

---

⭐ 如果这个项目对你有帮助，请给个Star支持一下！