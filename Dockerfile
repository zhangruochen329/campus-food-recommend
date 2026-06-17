# ============================================
# 校园周边美食推荐系统 - Docker 镜像
# ============================================

FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖（MySQL 客户端库等）
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        default-libmysqlclient-dev \
        gcc \
        pkg-config \
    && rm -rf /var/lib/apt/lists/*

# 复制 Python 依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目代码
COPY . .

# 创建静态资源目录
RUN mkdir -p /app/static/images

# 暴露端口
EXPOSE 5000

# 使用 gunicorn 启动（生产环境）
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
