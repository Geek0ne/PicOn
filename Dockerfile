# 使用 Python 3.11 slim 镜像
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 标签
LABEL org.opencontainers.image.title="PicOn"
LABEL org.opencontainers.image.description="PicOn - 批量图片压缩、水印添加、格式转换"
LABEL org.opencontainers.image.version="0.1.0"
LABEL org.opencontainers.image.source="https://github.com/yourname/PicOn"

# 安装系统依赖（Pillow 需要的库 + 字体 + libmagic）
RUN apt-get update && apt-get install -y --no-install-recommends \
    libjpeg-dev \
    libpng-dev \
    libwebp-dev \
    zlib1g-dev \
    fontconfig \
    fonts-dejavu-core \
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY app.py .
COPY templates/ templates/
COPY static/ static/

# 创建非 root 用户
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app

# 创建上传和输出目录，设置正确权限
RUN mkdir -p /tmp/uploads /tmp/outputs && chown -R appuser:appuser /tmp/uploads /tmp/outputs

USER appuser

# 暴露端口
EXPOSE 8080

# 健康检查
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# 生产启动命令：Gunicorn 多进程
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8080", "--timeout", "60", "--access-logfile", "-", "--error-logfile", "-", "app:app"]