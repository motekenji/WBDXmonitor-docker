# 多阶段构建：前端构建阶段
FROM node:18-alpine as frontend-build

# 设置工作目录
WORKDIR /app/frontend

# 复制前端package.json和package-lock.json
COPY frontend/package*.json ./

# 安装前端依赖
RUN npm ci

# 复制前端源代码
COPY frontend/ .

# 设置node_modules/.bin目录的执行权限
RUN chmod -R +x node_modules/.bin

# 构建前端应用
RUN npm run build

# 主镜像：Python + Nginx
FROM python:3.11-slim

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    nginx \
    supervisor \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

# 设置时区为中国标准时间
ENV TZ=Asia/Shanghai
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 复制后端requirements.txt并安装Python依赖
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制后端源代码
COPY backend/ .

# 创建日志目录
RUN mkdir -p /app/log

# 复制前端构建文件到nginx目录
COPY --from=frontend-build /app/frontend/dist /usr/share/nginx/html

# 创建nginx配置文件
RUN echo 'server {\n\
    listen 80;\n\
    server_name localhost;\n\
\n\
    # 前端静态文件\n\
    location / {\n\
        root /usr/share/nginx/html;\n\
        index index.html index.htm;\n\
        try_files $uri $uri/ /index.html;\n\
    }\n\
\n\
    # API代理到后端\n\
    location /api/ {\n\
        proxy_pass http://127.0.0.1:5000/api/;\n\
        proxy_set_header Host $host;\n\
        proxy_set_header X-Real-IP $remote_addr;\n\
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n\
        proxy_set_header X-Forwarded-Proto $scheme;\n\
    }\n\
}' > /etc/nginx/sites-available/default

# 创建supervisor配置文件
RUN echo '[supervisord]\n\
nodaemon=true\n\
\n\
[program:flask]\n\
command=python app.py\n\
directory=/app\n\
autostart=true\n\
autorestart=true\n\
stderr_logfile=/var/log/flask.err.log\n\
stdout_logfile=/var/log/flask.out.log\n\
\n\
[program:nginx]\n\
command=nginx -g "daemon off;"\n\
autostart=true\n\
autorestart=true\n\
stderr_logfile=/var/log/nginx.err.log\n\
stdout_logfile=/var/log/nginx.out.log' > /etc/supervisor/conf.d/supervisord.conf

# 暴露端口
EXPOSE 80

# 启动supervisor来管理nginx和flask
CMD ["/usr/bin/supervisord"]