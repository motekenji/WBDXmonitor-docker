# WBDXmonitor Web管理界面技术架构文档

## 1. Architecture design

```mermaid
graph TD
  A[用户浏览器] --> B[React前端应用]
  B --> C[Flask后端API]
  C --> D[Python监控模块]
  C --> E[配置文件系统]
  C --> F[日志文件系统]
  
  subgraph "前端层"
    B
  end
  
  subgraph "后端层"
    C
    D
  end
  
  subgraph "数据层"
    E
    F
  end
  
  subgraph "外部服务"
    G[钉钉机器人API]
    H[社交媒体平台API]
  end
  
  D --> G
  D --> H
```

## 2. Technology Description

* Frontend: React\@18 + Ant Design\@5 + Axios + Vite

* Backend: Flask\@2.3 + Flask-CORS + APScheduler

* Runtime: Python\@3.8+

## 3. Route definitions

| Route      | Purpose            |
| ---------- | ------------------ |
| /          | 主页重定向到监控控制台        |
| /dashboard | 监控控制台，显示系统状态和控制功能  |
| /platforms | 平台管理页面，管理四个平台的监控目标 |
| /dingtalk  | 钉钉配置页面，设置机器人参数     |
| /logs      | 运行日志页面，查看监控日志      |

## 4. API definitions

### 4.1 Core API

**监控控制相关**

```
GET /api/monitor/status
```

获取监控状态

Response:

| Param Name | Param Type | Description          |
| ---------- | ---------- | -------------------- |
| status     | string     | 监控状态：running/stopped |
| interval   | integer    | 运行间隔（分钟）             |
| last\_run  | string     | 最后运行时间               |
| next\_run  | string     | 下次运行时间               |

Example:

```json
{
  "status": "running",
  "interval": 30,
  "last_run": "2024-01-15 10:30:00",
  "next_run": "2024-01-15 11:00:00"
}
```

```
POST /api/monitor/start
```

启动监控

Response:

| Param Name | Param Type | Description |
| ---------- | ---------- | ----------- |
| success    | boolean    | 操作是否成功      |
| message    | string     | 操作结果消息      |

```
POST /api/monitor/stop
```

停止监控

```
POST /api/monitor/interval
```

设置运行间隔

Request:

| Param Name | Param Type | isRequired | Description |
| ---------- | ---------- | ---------- | ----------- |
| interval   | integer    | true       | 运行间隔（分钟）    |

**平台管理相关**

```
GET /api/platforms/weibo
```

获取微博监控列表

```
POST /api/platforms/weibo
```

添加微博UID

Request:

| Param Name | Param Type | isRequired | Description |
| ---------- | ---------- | ---------- | ----------- |
| uid        | string     | true       | 微博用户UID     |

```
DELETE /api/platforms/weibo/{uid}
```

删除微博UID

```
GET /api/platforms/bilibili
```

获取B站监控列表

```
POST /api/platforms/bilibili
```

添加B站用户昵称

```
DELETE /api/platforms/bilibili/{nickname}
```

删除B站用户昵称

```
GET /api/platforms/douyin
```

获取抖音监控URL

```
PUT /api/platforms/douyin
```

更新抖音监控URL

```
GET /api/platforms/xiaohongshu
```

获取小红书监控URL

```
PUT /api/platforms/xiaohongshu
```

更新小红书监控URL

**钉钉配置相关**

```
GET /api/dingtalk/config
```

获取钉钉配置

```
POST /api/dingtalk/config
```

更新钉钉配置

Request:

| Param Name | Param Type | isRequired | Description    |
| ---------- | ---------- | ---------- | -------------- |
| webhook    | string     | true       | 钉钉机器人webhook地址 |
| secret     | string     | false      | 加签密钥           |
| keyword    | string     | false      | 安全关键词          |

```
POST /api/dingtalk/test
```

测试钉钉机器人连接

**日志相关**

```
GET /api/logs
```

获取运行日志

Request:

| Param Name  | Param Type | isRequired | Description                            |
| ----------- | ---------- | ---------- | -------------------------------------- |
| platform    | string     | false      | 平台筛选：weibo/bilibili/douyin/xiaohongshu |
| start\_time | string     | false      | 开始时间                                   |
| end\_time   | string     | false      | 结束时间                                   |
| page        | integer    | false      | 页码                                     |
| limit       | integer    | false      | 每页数量                                   |

## 5. Server architecture diagram

```mermaid
graph TD
  A[Flask应用] --> B[路由控制层]
  B --> C[业务逻辑层]
  C --> D[监控管理服务]
  C --> E[配置管理服务]
  C --> F[日志管理服务]
  D --> G[APScheduler调度器]
  D --> H[监控模块接口]
  E --> I[配置文件操作]
  F --> J[日志文件操作]
  
  subgraph "Flask后端"
    A
    B
    C
    D
    E
    F
  end
  
  subgraph "调度层"
    G
  end
  
  subgraph "监控层"
    H
  end
  
  subgraph "存储层"
    I
    J
  end
```

## 6. Data model

### 6.1 Data model definition

```mermaid
erDiagram
  CONFIG {
    string webhook
    string secret
    string keyword
    integer interval
  }
  
  WEIBO_TARGETS {
    string uid
    string nickname
  }
  
  BILIBILI_TARGETS {
    string nickname
  }
  
  DOUYIN_TARGET {
    string url
  }
  
  XIAOHONGSHU_TARGET {
    string url
  }
  
  MONITOR_LOGS {
    datetime timestamp
    string platform
    string level
    string message
  }
```

### 6.2 Data Definition Language

**配置文件结构**

钉钉配置文件 (dingtalk\_config.py)

```python
# 钉钉机器人配置
DINGTALK_WEBHOOK = 'webhook_url'
DINGTALK_SECRET = 'secret_key'
SECURITY_KEYWORD = 'keyword'
```

系统配置文件 (config.json)

```json
{
  "monitor_interval": 30,
  "monitor_status": "stopped",
  "platforms": {
    "weibo": {
      "uids": ["1927305954", "7347878145", "6512991534"]
    },
    "bilibili": {
      "nicknames": ["老张是大佬"]
    },
    "douyin": {
      "url": "https://www.douyin.com/user/MS4wLjABAAAAnCz_s5xyosgWTo5lTxKCmoYX1-uiytDsAKBye1LbfDE"
    },
    "xiaohongshu": {
      "url": "https://www.xiaohongshu.com/user/profile/5ad2ede14eacab146f865fe9"
    }
  }
}
```

日志文件结构

```
# log/monitor.log
2024-01-15 10:30:00 [INFO] [WEIBO] 监控启动
2024-01-15 10:30:05 [INFO] [WEIBO] 发现新微博: 用户1927305954
2024-01-15 10:30:10 [INFO] [DINGTALK] 通知发送成功
2024-01-15 10:31:00 [INFO] [BILIBILI] 监控启动
2024-01-15 10:31:05 [ERROR] [BILIBILI] 获取用户信息失败
```

