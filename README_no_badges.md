# 图片压缩添加水印 Web 系统

> **生产级安全、Docker 化部署、多平台适配**的图片处理在线工具


---

## 📖 目录

- [✨ 功能特性](#-功能特性)
- [🔒 安全加固详解](#-安全加固详解)
- [🏗️ 架构设计](#️-架构设计)
- [🚀 快速开始](#-快速开始)
- [📦 生产环境部署](#-生产环境部署)
- ☁️ [多平台部署方案](#️-多平台部署方案)
- [⚙️ 配置参数](#️-配置参数)
- [🔧 开发指南](#-开发指南)
- [📊 监控与运维](#-监控与运维)
- [❓ 常见问题](#-常见问题)

---

## ✨ 功能特性

### 核心处理能力
| 功能 | 说明 | 参数范围 |
|------|------|----------|
| **图片压缩** | 质量可调、尺寸限制、多格式输出 | 质量 10-100%，最大宽高 5000px |
| **文字水印** | 自定义文字、9 种位置、字体/颜色/透明度可调 | 字体 12-200px，透明度 0-100% |
| **图片水印** | 上传 PNG/透明图、缩放比例、同 9 种位置 | 缩放 5%-50% |
| **实时预览** | 原图/处理后对比、文件大小、压缩率统计 | - |
| **批量下载** | 处理完成一键下载、保留原始文件名 | - |

### 支持格式
- **输入**：JPG、PNG、WebP、BMP、TIFF
- **输出**：JPEG（推荐照片）、PNG（透明背景）、WebP（现代格式）

### 交互体验
- 拖拽/点击上传、实时参数调整、Toast 提示
- 响应式布局，移动端友好
- 无需注册，开箱即用（内网模式）

---

## 🔒 安全加固详解

本系统针对公网暴露场景进行了**全方位安全加固**，以下是风险点与修复方案的对照表：

### 风险矩阵与修复

| # | 风险点 | 等级 | 修复方案 | 实现位置 |
|---|--------|------|----------|----------|
| 1 | **无身份认证** | 🔴 Critical | Basic Auth（环境变量配置），未设置时自动关闭（内网兼容） | `app.py:require_auth` |
| 2 | **无访问限流** | 🔴 Critical | Flask-Limiter + Redis 存储，默认 200/h, 50/min；处理接口 30/min, 10/s | `app.py:Limiter` |
| 3 | **明文传输** | 🔴 Critical | Caddy 自动申请 Let's Encrypt 证书，强制 HTTPS，HSTS 预加载 | `Caddyfile` |
| 4 | **恶意文件上传** | 🔴 Critical | 双重验证：扩展名 + `python-magic` 检测真实 MIME 类型 | `app.py:validate_mime_type` |
| 5 | **路径遍历下载** | 🟠 High | `secure_filename` + 绝对路径存在性检查 | `app.py:download_file` |
| 6 | **参数注入/越界** | 🟠 High | 所有用户输入做范围限制（质量、字体、透明度、缩放、文本长度） | `app.py:process_image` |
| 7 | **临时文件堆积** | 🟠 High | 后台定时清理（默认 1 小时过期，5 分钟扫描一次） | `app.py:cleanup_old_files` |
| 8 | **无审计日志** | 🟡 Medium | structlog 结构化 JSON 日志，请求/响应/错误全链路追踪 | `app.py:log_request/response` |
| 9 | **开发版服务器** | 🟡 Medium | Gunicorn 4 worker 多进程生产部署 | `Dockerfile:CMD` |
| 10 | **资源无限制** | 🟡 Medium | Docker 资源限制：CPU 1核、内存 512MB、PIDS 限制 | `docker-compose.prod.yml` |
| 11 | **安全头缺失** | 🟢 Low | Caddy 注入 HSTS、CSP、X-Frame-Options、Referrer-Policy 等 | `Caddyfile:header` |
| 12 | **大文件 DoS** | 🟢 Low | Nginx/Caddy 层面限制 20MB，Flask `MAX_CONTENT_LENGTH` 二次校验 | `Caddyfile:request_body` |

### 安全架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      公网用户                                 │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTPS (TLS 1.3)
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  Caddy (反代 + 自动 HTTPS + 安全头 + 限流 20MB)              │
│  • 自动 Let's Encrypt 证书                                    │
│  • HSTS / CSP / X-Frame-Options                              │
│  • 请求体大小限制                                             │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP (内网)
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  Gunicorn (4 Workers) + Flask App                           │
│  • Basic Auth 认证                                            │
│  • Flask-Limiter 限流 (Redis 存储)                           │
│  • MIME 类型双重验证                                          │
│  • 参数边界校验                                               │
│  • 结构化审计日志                                             │
│  • 后台定时清理过期文件                                       │
└──────────────────────────┬──────────────────────────────────┘
                           │ Redis 连接
                           ▼
              ┌────────────────────────┐
              │     Redis (限流存储)     │
              │  • maxmemory 128MB      │
              │  • LRU 淘汰策略          │
              └────────────────────────┘
```

---

## 🏗️ 架构设计

### 目录结构
```
image-watermark-web/
├── app.py                      # 主应用 (Flask + 安全中间件)
├── Dockerfile                  # 生产镜像构建
├── docker-compose.yml          # 开发/测试环境编排
├── docker-compose.prod.yml     # 生产环境编排 (Redis + App + Caddy)
├── Caddyfile                   # Caddy 自动 HTTPS 配置
├── requirements.txt            # Python 依赖
├── generate_auth.py            # Basic Auth 哈希生成工具
├── deploy.sh                   # 一键部署脚本
├── .env.example                # 环境变量模板
├── .env                        # 环境变量 (生产环境需创建)
├── templates/
│   └── index.html              # 前端页面
├── static/                     # 静态资源 (预留)
├── data/                       # 数据持久化目录
│   ├── uploads/                # 上传临时文件
│   └── outputs/                # 处理后文件
└── logs/                       # 日志目录
    └── caddy/                  # Caddy 访问日志
```

### 技术栈
| 层级 | 技术 | 版本 | 说明 |
|------|------|------|------|
| **Web 框架** | Flask | 3.0.3 | 轻量、灵活 |
| **WSGI 服务器** | Gunicorn | 21.2.0 | 多进程生产部署 |
| **图片处理** | Pillow | 10.4.0 | 功能完善的图像库 |
| **限流** | Flask-Limiter | 3.5.0 | Redis/内存双模式 |
| **文件类型检测** | python-magic | 0.4.27 | 基于 libmagic 真实 MIME 检测 |
| **日志** | structlog | 24.1.0 | 结构化 JSON 日志 |
| **缓存/限流存储** | Redis | 7-alpine | 高性能键值存储 |
| **反代/HTTPS** | Caddy | 2-alpine | 自动证书、零配置 |
| **容器编排** | Docker Compose | v2 | 标准化部署 |

---

## 🚀 快速开始

### 方式一：Docker 一键运行（内网/测试环境）

```bash
# 1. 克隆/进入项目目录
cd /root/image-watermark-web

# 2. 构建并启动（无认证，直接可用）
docker compose up -d --build

# 3. 访问
# 浏览器打开：http://<服务器IP>:8080
```

> **注意**：测试环境未设置 `AUTH_PASSWORD_HASH`，认证自动关闭，**仅限内网/受信环境使用**。

### 方式二：本地开发运行

```bash
# 1. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 安装系统依赖 (Ubuntu/Debian)
sudo apt-get update && sudo apt-get install -y libjpeg-dev libpng-dev libwebp-dev zlib1g-dev fontconfig fonts-dejavu-core libmagic1

# 4. 运行
export AUTH_PASSWORD_HASH=""  # 留空关闭认证
python app.py

# 5. 访问 http://localhost:8080
```

---

## 📦 生产环境部署

### 前置要求
- **域名** 1 个（已实名备案，如在中国大陆）
- **云服务器** 1 台（公网 IP，建议 2C2G 以上）
- **DNS 解析** 域名 A 记录 → 服务器公网 IP
- **开放端口** 80、443（云厂商安全组/防火墙）

### 部署步骤

#### 1. 生成认证凭据
```bash
cd /root/image-watermark-web
python generate_auth.py
# 输入用户名/密码，得到类似：
# AUTH_USERNAME=admin
# AUTH_PASSWORD_HASH=pbkdf2:sha256:600000$xyz...
```

#### 2. 创建生产环境配置
```bash
# 复制模板
cp .env.example .env

# 编辑 .env，必须填入：
# AUTH_PASSWORD_HASH=pbkdf2:sha256:600000$...  # 上一步生成的哈希
# 其余可保持默认或按需调整
vim .env
```

#### 3. 配置域名
```bash
# 编辑 Caddyfile，将 your-domain.com 替换为真实域名
vim Caddyfile
# 示例：
# watermark.yourdomain.com {
#     reverse_proxy image-watermark:8080
#     ...
# }
```

#### 4. 一键部署
```bash
# 赋予执行权限（首次）
chmod +x deploy.sh

# 运行部署脚本（含配置检查、构建、健康检查）
./deploy.sh
```

#### 5. 验证
- 打开 `https://your-domain.com` → 应显示登录框
- 输入步骤 1 设置的用户名/密码 → 进入主界面
- 上传图片测试全流程

---

## ☁️ 多平台部署方案

根据场景选择最适合的方案：

### 方案对比表

| 平台 | 适用场景 | 成本 | 运维难度 | HTTPS | 认证 | 推荐指数 |
|------|----------|------|----------|-------|------|----------|
| **自有 VPS + Caddy** | 正式服务、数据合规、长期运行 | ¥30-100/月 | ⭐⭐ | 自动 | 内置 | ⭐⭐⭐⭐⭐ |
| **Cloudflare Tunnel** | 无公网 IP、临时演示、内网穿透 | 免费 | ⭐ | 自动 | Access | ⭐⭐⭐⭐ |
| **Fly.io** | 全托管、全球边缘、按量付费 | 免费额度含 | ⭐ | 自动 | 需自行 | ⭐⭐⭐⭐ |
| **Railway** | 简单部署、GitOps、预览环境 | $5/月起 | ⭐ | 自动 | 需自行 | ⭐⭐⭐⭐ |
| **Render** | 静态站点+Web Service、免费 TLS | 免费额度含 | ⭐ | 自动 | 需自行 | ⭐⭐⭐ |
| **Kubernetes (K8s)** | 高可用、弹性伸缩、企业级 | 高 | ⭐⭐⭐⭐ | Cert-Manager | OAuth2-Proxy | ⭐⭐⭐ |
| **Cloud Run** | Serverless、极低流量、按请求付费 | 极低 | ⭐ | 自动 | IAP | ⭐⭐⭐ |

---

### 1️⃣ Cloudflare Tunnel（零配置、免费、推荐内网穿透）

**适合**：无公网 IP、家庭/办公室服务器、临时公网演示

```bash
# 1. 安装 cloudflared
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb

# 2. 登录授权
cloudflared tunnel login

# 3. 创建隧道
cloudflared tunnel create image-watermark

# 4. 配置路由（假设域名 watermark.yourdomain.com）
cloudflared tunnel route dns image-watermark watermark.yourdomain.com

# 5. 运行隧道（指向本地 8080）
cloudflared tunnel --url http://localhost:8080 run image-watermark
```

**进阶：作为 systemd 服务常驻**
```ini
# /etc/systemd/system/cloudflared-image-watermark.service
[Unit]
Description=Cloudflare Tunnel for Image Watermark
After=network.target

[Service]
Type=simple
User=root
ExecStart=/usr/local/bin/cloudflared tunnel --url http://localhost:8080 run image-watermark
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now cloudflared-image-watermark
```

**优势**：
- ✅ 无需开放防火墙端口
- ✅ 自动 HTTPS + 证书管理
- ✅ Cloudflare WAF/DDoS 防护
- ✅ Cloudflare Access 零信任认证（可接 GitHub/Google/OIDC/邮箱 PIN）

---

### 2️⃣ Fly.io（全托管容器平台）

**适合**：不想管服务器、想全球边缘分发、按量付费

```bash
# 1. 安装 flyctl
curl -L https://fly.io/install.sh | sh

# 2. 登录
fly auth login

# 3. 初始化项目（会生成 fly.toml）
fly launch --dockerfile Dockerfile --name image-watermark --no-deploy

# 4. 编辑 fly.toml 添加环境变量
# [env]
#   AUTH_PASSWORD_HASH = "pbkdf2:sha256:600000$..."
#   REDIS_URL = "redis://redis:6379/0"  # 如需 Redis 需另创建

# 5. 设置密钥（不写在 fly.toml 明文）
fly secrets set AUTH_PASSWORD_HASH="pbkdf2:sha256:600000$..."

# 6. 部署
fly deploy

# 7. 访问 https://image-watermark.fly.dev
```

**fly.toml 示例**：
```toml
app = "image-watermark"
primary_region = "hkg"  # 香港节点，国内访问快

[build]
  dockerfile = "Dockerfile"

[env]
  LOG_JSON = "true"
  LOG_LEVEL = "INFO"

[[services]]
  internal_port = 8080
  protocol = "tcp"
  [[services.ports]]
    port = 80
    handlers = ["http"]
  [[services.ports]]
    port = 443
    handlers = ["tls", "http"]

[mounts]
  source = "watermark_data"
  destination = "/tmp/outputs"
```

---

### 3️⃣ Railway（GitOps、零配置部署）

**适合**：Git 仓库管理、预览环境、团队协作

```bash
# 1. 推送代码到 GitHub/GitLab
git init && git add . && git commit -m "init"
git remote add origin https://github.com/yourname/image-watermark-web.git
git push -u origin main

# 2. Railway 连接仓库
# 访问 https://railway.app → New Project → Deploy from GitHub

# 3. 添加 Redis 服务
# Railway Dashboard → Add Service → Database → Redis

# 4. 设置环境变量
# AUTH_PASSWORD_HASH=pbkdf2:sha256:600000$...
# REDIS_URL=redis://redis:6379/0  # Railway 自动注入

# 5. 自动部署完成，获得 https://xxx.up.railway.app
```

---

### 4️⃣ Kubernetes (K8s) 完整部署

**适合**：企业级、高可用、GitOps、服务网格

```yaml
# k8s/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: image-watermark
---
# k8s/redis.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redis
  namespace: image-watermark
spec:
  replicas: 1
  selector:
    matchLabels:
      app: redis
  template:
    metadata:
      labels:
        app: redis
    spec:
      containers:
      - name: redis
        image: redis:7-alpine
        command: ["redis-server", "--appendonly", "yes", "--maxmemory", "128mb", "--maxmemory-policy", "allkeys-lru"]
        ports:
        - containerPort: 6379
        volumeMounts:
        - name: data
          mountPath: /data
        resources:
          limits:
            memory: "256Mi"
            cpu: "200m"
      volumes:
      - name: data
        emptyDir: {}  # 生产建议用 PVC
---
apiVersion: v1
kind: Service
metadata:
  name: redis
  namespace: image-watermark
spec:
  ports:
  - port: 6379
  selector:
    app: redis
---
# k8s/app.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: image-watermark
  namespace: image-watermark
spec:
  replicas: 2
  selector:
    matchLabels:
      app: image-watermark
  template:
    metadata:
      labels:
        app: image-watermark
    spec:
      containers:
      - name: app
        image: your-registry/image-watermark-web:latest
        ports:
        - containerPort: 8080
        env:
        - name: AUTH_PASSWORD_HASH
          valueFrom:
            secretKeyRef:
              name: watermark-secrets
              key: auth-password-hash
        - name: REDIS_URL
          value: "redis://redis:6379/0"
        - name: LOG_JSON
          value: "true"
        resources:
          limits:
            memory: "512Mi"
            cpu: "1000m"
          requests:
            memory: "256Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 10
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 5
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: image-watermark
  namespace: image-watermark
spec:
  ports:
  - port: 8080
    targetPort: 8080
  selector:
    app: image-watermark
---
# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: image-watermark
  namespace: image-watermark
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/proxy-body-size: "20m"
    nginx.ingress.kubernetes.io/proxy-read-timeout: "60"
    nginx.ingress.kubernetes.io/proxy-send-timeout: "60"
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - watermark.yourdomain.com
    secretName: watermark-tls
  rules:
  - host: watermark.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: image-watermark
            port:
              number: 8080
---
# k8s/secret.yaml (kubectl create secret 后应用)
apiVersion: v1
kind: Secret
metadata:
  name: watermark-secrets
  namespace: image-watermark
type: Opaque
stringData:
  auth-password-hash: "pbkdf2:sha256:600000$..."
```

**部署命令**：
```bash
# 1. 创建命名空间和基础设施
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/redis.yaml

# 2. 创建密钥
kubectl create secret generic watermark-secrets \
  --from-literal=auth-password-hash="pbkdf2:sha256:600000$..." \
  -n image-watermark

# 3. 部署应用和 Ingress
kubectl apply -f k8s/app.yaml
kubectl apply -f k8s/ingress.yaml

# 4. 检查状态
kubectl get pods -n image-watermark -w
kubectl get ingress -n image-watermark
```

---

### 5️⃣ Google Cloud Run (Serverless 容器)

**适合**：极低流量、按请求付费、完全托管

```bash
# 1. 构建并推送镜像
gcloud builds submit --tag gcr.io/PROJECT_ID/image-watermark-web .

# 2. 部署到 Cloud Run
gcloud run deploy image-watermark \
  --image gcr.io/PROJECT_ID/image-watermark-web \
  --platform managed \
  --region asia-east1 \
  --allow-unauthenticated \
  --set-env-vars AUTH_PASSWORD_HASH="pbkdf2:sha256:600000$...",LOG_JSON=true \
  --memory 512Mi \
  --cpu 1 \
  --max-instances 10 \
  --min-instances 0 \
  --concurrency 80 \
  --timeout 60s
```

---

## ⚙️ 配置参数

### 环境变量完整列表

| 变量名 | 默认值 | 说明 | 生产环境建议 |
|--------|--------|------|--------------|
| `AUTH_USERNAME` | `admin` | Basic Auth 用户名 | 自定义 |
| `AUTH_PASSWORD_HASH` | `""` | **Basic Auth 密码哈希（留空关闭认证）** | **必须设置** |
| `RATE_LIMIT_DEFAULT` | `200 per hour;50 per minute` | 全局限流规则 | 按流量调整 |
| `RATE_LIMIT_PROCESS` | `30 per minute;10 per second` | 处理接口限流 | 按并发调整 |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis 连接地址 | 生产用实例地址 |
| `FILE_MAX_AGE_HOURS` | `1` | 临时文件最大保留小时数 | 1-24 |
| `CLEANUP_INTERVAL_SECONDS` | `300` | 清理扫描间隔秒数 | 300-3600 |
| `LOG_LEVEL` | `INFO` | 日志级别 | `INFO` 或 `WARNING` |
| `LOG_JSON` | `true` | 是否输出 JSON 格式日志 | `true` |
| `TZ` | `Asia/Shanghai` | 时区 | 按部署地域设置 |
| `MAX_CONTENT_LENGTH` | `20971520` (20MB) | Flask 最大上传体积 | 按需调整 |

### 限流规则语法

```
"200 per hour;50 per minute"
# 含义：每小时最多 200 请求，每分钟最多 50 请求
# 支持单位：second, minute, hour, day, month, year
# 多规则用分号分隔，取最严格者
```

---

## 🔧 开发指南

### 本地开发环境搭建

```bash
# 1. Fork/Clone 仓库
git clone https://github.com/yourname/image-watermark-web.git
cd image-watermark-web

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装开发依赖
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 mypy pre-commit

# 4. 安装 pre-commit 钩子
pre-commit install

# 5. 运行测试
pytest -v --cov=app

# 6. 代码格式化
black app.py templates/
flake8 app.py
mypy app.py
```

### 添加新功能流程

1. **创建分支**：`git checkout -b feat/new-feature`
2. **编写代码**：遵循现有代码风格、添加类型注解
3. **编写测试**：覆盖核心逻辑、边界情况
4. **运行测试**：`pytest -v` 确保通过
5. **提交 PR**：关联 Issue、填写变更说明
6. **代码审查**：通过后合并到主分支

### 扩展水印类型

在 `app.py` 中添加新水印处理函数：
```python
def add_custom_watermark(img, params):
    # 实现自定义水印逻辑
    return img

# 在 process_image 中调用
if custom_watermark_enabled:
    img = add_custom_watermark(img, custom_params)
```

---

## 📊 监控与运维

### 健康检查
```bash
# 容器级
docker ps --filter "name=image-watermark" --format "table {{.Names}}\t{{.Status}}"

# 应用级
curl -s https://your-domain.com/health | jq .

# 预期返回
{"status":"ok","timestamp":"2027-01-01T00:00:00.000000"}
```

### 日志查看
```bash
# 应用日志 (JSON 格式)
docker compose -f docker-compose.prod.yml logs -f image-watermark | jq .

# Caddy 访问日志
docker compose -f docker-compose.prod.yml logs -f caddy

# Redis 日志
docker compose -f docker-compose.prod.yml logs -f redis
```

### 关键指标监控建议

| 指标 | 告警阈值 | 说明 |
|------|----------|------|
| 容器 CPU 使用率 | > 80% 持续 5 分钟 | 考虑扩容或优化 |
| 容器内存使用率 | > 85% | 可能有内存泄漏 |
| 磁盘使用率 | > 80% | 临时文件清理失效 |
| Redis 内存 | > 100MB | 检查限流键积压 |
| 请求错误率 | > 5% | 业务异常 |
| 平均响应时间 | > 5s | 性能退化 |
| 证书过期时间 | < 30 天 | 自动续期失败 |

### 证书自动续期
Caddy 内置 Let's Encrypt 自动续期，**无需人工干预**。确保：
- 域名 DNS 解析正常
- 80/443 端口可达
- Caddy 容器持续运行

手动检查：
```bash
# 查看证书状态
docker exec image-watermark-caddy caddy list-certificates
```

### 备份与恢复
```bash
# 备份配置和数据
tar -czf backup-$(date +%Y%m%d).tar.gz \
  .env Caddyfile docker-compose.prod.yml data/

# 恢复
tar -xzf backup-20270101.tar.gz
./deploy.sh
```

---

## ❓ 常见问题

### Q1: 上传大图片报错 "413 Request Entity Too Large"
**A**：检查三层限制：
1. Caddy `request_body.max_size` (默认 20MB)
2. Flask `MAX_CONTENT_LENGTH` (默认 20MB)
3. 云厂商/负载均衡器限制（如 Nginx `client_max_body_size`）

### Q2: 认证总是失败 / 无法登录
**A**：排查步骤：
1. 确认 `.env` 中 `AUTH_PASSWORD_HASH` 正确（用 `generate_auth.py` 生成）
2. 确认容器已重启加载新环境变量：`docker compose restart image-watermark`
3. 检查浏览器是否缓存了旧凭据，尝试无痕模式
4. 查看日志：`docker logs image-watermark-web | grep auth_failed`

### Q3: 处理接口返回 429 Too Many Requests
**A**：触发限流。调整 `.env`：
```bash
RATE_LIMIT_PROCESS=100 per minute;20 per second
```
或增加 Redis 实例规格。

### Q4: 图片处理后颜色异常/透明背景变黑
**A**：Pillow 处理 RGBA 转 JPEG 时会丢失透明度。代码已处理：
- JPEG 输出自动白底合成
- PNG/WebP 保留透明通道
如需自定义背景色，修改 `compress_image` 函数。

### Q5: 容器频繁重启 / OOM Killed
**A**：检查内存限制：
```bash
# 调整 docker-compose.prod.yml
deploy:
  resources:
    limits:
      memory: 1G  # 增加内存限制
```
或优化代码：大图片流式处理、及时释放 PIL 对象。

### Q6: Caddy 证书申请失败
**A**：常见原因：
- 域名未解析到服务器 IP（`dig +short your-domain.com`）
- 80/443 端口被占用或防火墙拦截
- 域名在 Let's Encrypt 速率限制内（每周 50 次/域名）
- 检查日志：`docker logs image-watermark-caddy`

### Q7: 如何自定义字体？
**A**：
1. 将 `.ttf` 字体文件放入 `static/fonts/`
2. 修改 `Dockerfile` 复制字体：
```dockerfile
COPY static/fonts/ /usr/share/fonts/truetype/custom/
RUN fc-cache -fv
```
3. 修改 `app.py` 字体路径：
```python
font = ImageFont.truetype("/usr/share/fonts/truetype/custom/YourFont.ttf", font_size)
```

### Q8: 如何添加 OAuth2/SSO 登录（替代 Basic Auth）？
**A**：推荐方案：
- **Cloudflare Access**：零代码接入 GitHub/Google/OIDC
- **OAuth2-Proxy**：部署在 Caddy 前面，支持多种 Provider
- **Authelia/Keycloak**：企业级身份管理

示例（OAuth2-Proxy + Caddy）：
```caddyfile
# Caddyfile
your-domain.com {
    reverse_proxy oauth2-proxy:4180
}

# oauth2-proxy 配置通过环境变量注入
```

### Q9: 如何启用 HTTP/3 (QUIC)？
**A**：Caddy 默认支持。在 `Caddyfile` 全局块取消注释：
```caddyfile
{
    experimental_http3
}
```
需确保 UDP 443 端口开放。

### Q10: 生产环境建议使用对象存储替代本地临时文件？
**A**：是。当前 `/tmp/outputs` 本地存储存在单点故障和扩容限制。改造方向：
1. 处理完成直接上传到 S3/MinIO/OSS/COS
2. 下载接口生成预签名 URL 重定向
3. 配合 CDN 加速下载
4. 生命周期策略自动清理过期对象

---

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE)

---

## 🤝 贡献指南

欢迎 Issue 和 PR！

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feat/amazing-feature`
3. 提交变更：`git commit -m 'Add amazing feature'`
4. 推送分支：`git push origin feat/amazing-feature`
5. 发起 Pull Request

---

## 📞 支持与反馈

- **Issues**：[GitHub Issues](https://github.com/yourname/image-watermark-web/issues)
- **Discussions**：[GitHub Discussions](https://github.com/yourname/image-watermark-web/discussions)
- **Security**：发现安全漏洞请发邮件至 security@yourdomain.com（而非公开 Issue）

---

## 🙏 致谢

- [Flask](https://flask.palletsprojects.com/) - 微框架
- [Pillow](https://python-pillow.org/) - 图像处理
- [Caddy](https://caddyserver.com/) - 自动 HTTPS 服务器
- [Flask-Limiter](https://flask-limiter.readthedocs.io/) - 限流扩展
- [structlog](https://www.structlog.org/) - 结构化日志
- [Cloudflare](https://www.cloudflare.com/) - Tunnel & 安全服务

---

> **提示**：本项目持续迭代中，建议 Star/Fork 关注更新。生产环境使用前请务必阅读 [SECURITY.md](SECURITY.md) 并完成安全配置清单。