# 部署指南 v0.1

> 图片水印工箱 - 多环境部署指南

---

## 📋 部署方案对比

| 方案 | 适用场景 | 成本 | 运维难度 | HTTPS | 推荐指数 |
|------|----------|------|----------|-------|----------|
| **自有 VPS + Caddy** | 正式服务、数据合规、长期运行 | ¥30-100/月 | ⭐⭐ | 自动 | ⭐⭐⭐⭐⭐ |
| **Cloudflare Tunnel** | 无公网 IP、临时演示、内网穿透 | 免费 | ⭐ | 自动 | ⭐⭐⭐⭐ |
| **Fly.io** | 全托管、全球边缘、按量付费 | 免费额度含 | ⭐ | 自动 | ⭐⭐⭐⭐ |
| **Railway** | 简单部署、GitOps、预览环境 | $5/月起 | ⭐ | 自动 | ⭐⭐⭐⭐ |
| **Render** | 静态站点+Web Service、免费 TLS | 免费额度含 | ⭐ | 自动 | ⭐⭐⭐ |
| **Kubernetes (K8s)** | 高可用、弹性伸缩、企业级 | 高 | ⭐⭐⭐⭐ | Cert-Manager | ⭐⭐⭐ |
| **Cloud Run** | Serverless、极低流量、按请求付费 | 极低 | ⭐ | 自动 | ⭐⭐⭐ |

---

## 🐳 方案一：自有 VPS + Caddy (推荐)

### 前置要求
- 域名 1 个（已实名备案，如在中国大陆）
- 云服务器 1 台（公网 IP，建议 2C2G 以上，Ubuntu 22.04+）
- DNS 解析：域名 A 记录 → 服务器公网 IP
- 开放端口：80、443、22 (SSH)

### 部署步骤

#### 1. 服务器初始化
```bash
# 更新系统
sudo apt-get update && sudo apt-get upgrade -y

# 安装 Docker + Docker Compose
curl -fsSL https://get.docker.com | bash
sudo usermod -aG docker $USER
newgrp docker

# 验证
docker compose version
```

#### 2. 部署项目
```bash
# 克隆项目
git clone https://github.com/yourname/image-watermark-web.git
cd image-watermark-web

# 生成认证凭据
python3 generate_auth.py
# 输入用户名/密码 → 得到 AUTH_PASSWORD_HASH

# 创建生产环境配置
cp .env.example .env
# 编辑 .env，必须填入：
# AUTH_PASSWORD_HASH=pbkdf2:sha256:600000$...
# 可选调整：RATE_LIMIT_*、REDIS_URL、FILE_MAX_AGE_HOURS 等

# 配置域名 (编辑 Caddyfile)
# 将 your-domain.com 替换为真实域名
vim Caddyfile
# 示例：
# watermark.yourdomain.com {
#     reverse_proxy image-watermark:8080
#     header { Strict-Transport-Security "max-age=31536000" }
# }

# 一键部署
chmod +x deploy.sh
./deploy.sh
```

#### 3. 验证部署
```bash
# 检查容器状态
docker compose -f docker-compose.prod.yml ps

# 查看日志
docker compose -f docker-compose.prod.yml logs -f

# 健康检查
curl https://your-domain.com/health
# 应返回 {"status":"ok",...}

# 测试主页
curl -I https://your-domain.com
# 应返回 200 OK
```

### 维护命令
```bash
# 查看日志
docker compose -f docker-compose.prod.yml logs -f image-watermark
docker compose -f docker-compose.prod.yml logs -f caddy

# 重启服务
docker compose -f docker-compose.prod.yml restart

# 更新代码后重新部署
git pull
./deploy.sh

# 停止服务
docker compose -f docker-compose.prod.yml down

# 备份数据
tar -czf backup-$(date +%Y%m%d).tar.gz .env Caddyfile docker-compose.prod.yml data/
```

### 环境变量完整列表

| 变量 | 默认值 | 说明 | 生产建议 |
|------|--------|------|----------|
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

---

## ☁️ 方案二：Cloudflare Tunnel (零配置、免费)

适用场景：无公网 IP、家庭/办公室服务器、临时公网演示

```bash
# 1. 安装 cloudflared
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb

# 2. 登录授权 (打开浏览器登录 Cloudflare)
cloudflared tunnel login

# 3. 创建隧道
cloudflared tunnel create image-watermark

# 4. 配置路由 (假设域名 watermark.yourdomain.com)
cloudflared tunnel route dns image-watermark watermark.yourdomain.com

# 5. 运行隧道 (指向本地 8080)
cloudflared tunnel --url http://localhost:8080 run image-watermark
```

**作为 systemd 服务常驻**:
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

**优势**:
- ✅ 无需开放防火墙端口
- ✅ 自动 HTTPS + 证书管理
- ✅ Cloudflare WAF/DDoS 防护
- ✅ Cloudflare Access 零信任认证 (可接 GitHub/Google/OIDC/邮箱 PIN)

---

## ☁️ 方案三：Fly.io (全托管容器平台)

```bash
# 1. 安装 flyctl
curl -L https://fly.io/install.sh | sh

# 2. 登录
fly auth login

# 3. 初始化项目
fly launch --dockerfile Dockerfile --name image-watermark --no-deploy

# 4. 编辑 fly.toml 添加环境变量
# [env]
#   AUTH_PASSWORD_HASH = "pbkdf2:sha256:600000$..."
#   REDIS_URL = "redis://redis:6379/0"

# 5. 设置密钥 (不写在 fly.toml 明文)
fly secrets set AUTH_PASSWORD_HASH="pbkdf2:sha256:600000$..."

# 6. 部署
fly deploy

# 7. 访问 https://image-watermark.fly.dev
```

**fly.toml 示例**:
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

## 🚂 方案四：Railway (GitOps 零配置)

```bash
# 1. 推送代码到 GitHub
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

## 🚢 方案五：Kubernetes (K8s) 完整部署

### 资源清单结构
```
k8s/
├── namespace.yaml
├── redis.yaml
├── app.yaml
├── ingress.yaml
└── secret.yaml
```

### 部署命令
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

完整 K8s 清单见 [k8s/](k8s/) 目录。

---

## 🔧 常用运维操作

### 日志查看
```bash
# Docker Compose
docker compose -f docker-compose.prod.yml logs -f image-watermark
docker compose -f docker-compose.prod.yml logs -f caddy
docker compose -f docker-compose.prod.yml logs -f redis

# Kubernetes
kubectl logs -n image-watermark -l app=image-watermark -f
kubectl logs -n image-watermark -l app=redis -f
```

### 健康检查
```bash
# 应用级
curl -s https://your-domain.com/health | jq .

# 容器级
docker ps --filter "name=image-watermark" --format "table {{.Names}}\t{{.Status}}"
```

### 证书自动续期
Caddy 内置 Let's Encrypt 自动续期，**无需人工干预**。确保：
- 域名 DNS 解析正常
- 80/443 端口可达
- Caddy 容器持续运行

手动检查：
```bash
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

### 扩容建议
```yaml
# docker-compose.prod.yml 中调整
deploy:
  resources:
    limits:
      cpus: '2.0'
      memory: 1G
    reservations:
      cpus: '1.0'
      memory: 512M
```

---

## 🚨 故障排查

| 现象 | 排查步骤 |
|------|----------|
| 502 Bad Gateway | 1. `docker ps` 检查容器状态 2. `docker logs image-watermark-web` 查看应用日志 3. 检查 Caddy 配置和 upstream 地址 |
| 证书申请失败 | 1. `dig +short your-domain.com` 检查 DNS 2. 确认 80/443 端口可达 3. `docker logs image-watermark-caddy` 查看 Caddy 日志 |
| 认证总是失败 | 1. 确认 `.env` 中 `AUTH_PASSWORD_HASH` 正确 2. `docker compose restart image-watermark` 重启加载新配置 3. 清理浏览器缓存/无痕模式测试 |
| 429 Too Many Requests | 1. 调整 `.env` 限流配置 2. 增加 Redis 实例规格 3. 检查是否被恶意请求攻击 |
| 容器频繁重启/OOM | 1. `docker stats` 查看内存使用 2. 调整 `deploy.resources.limits.memory` 3. 检查代码内存泄漏 |

---

## 📞 获取帮助

- **部署问题**: [GitHub Issues](https://github.com/yourname/image-watermark-web/issues)
- **安全漏洞**: security@yourdomain.com
- **文档改进**: PR 欢迎

---

> **提示**: 生产环境部署前请务必完成安全配置清单（认证、限流、HTTPS、备份、监控）。