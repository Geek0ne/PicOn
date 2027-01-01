# 图片水印工箱 v0.1

> **批量图片压缩、水印添加、格式转换、REST API** — 开箱即用的图片处理工具箱

[![Docker](https://img.shields.io/badge/Docker-Ready-blue?logo=docker)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-green?logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)
[![Version](https://img.shields.io/badge/Version-0.1.0-orange)]()

---

## ✨ 核心功能

| 功能 | 说明 |
|------|------|
| **批量处理** | 多文件并发上传、实时进度条、一键 ZIP 打包下载 |
| **智能压缩** | JPEG/PNG/WebP 多格式输出，质量 10-100% 可调，尺寸限制 |
| **文字水印** | 自定义文字、9 种位置、字体/颜色/透明度/平铺全图 |
| **图片水印** | 上传 PNG/透明图、缩放比例、9 种位置、透明度可调 |
| **动态变量** | `{date}` `{time}` `{filename}` `{username}` `{width}x{height}` 等占位符 |
| **二维码水印** | 链接/文本生成 QR 码、多级纠错、自定义前景/背景色 |
| **水印模板** | 保存/加载/导入导出/重命名/删除，一键应用常用配置 |
| **EXIF 选项** | 保留全部 / 仅保留方向 / 全部剥离 / 自定义标签写入 |
| **REST API** | 标准化接口，OpenAPI 文档，异步任务，Webhook 回调 |
| **批量 ZIP** | 一次上传多图，处理后自动打包 ZIP 返回下载 |

---

## 🚀 快速开始

### Docker 一键运行（推荐）

```bash
# 1. 克隆项目
git clone https://github.com/yourname/image-watermark-web.git
cd image-watermark-web

# 2. 生成认证密码（可选，留空则无认证）
python generate_auth.py
# 输入用户名/密码 → 得到 AUTH_PASSWORD_HASH

# 3. 创建环境配置
cp .env.example .env
# 编辑 .env，填入 AUTH_PASSWORD_HASH

# 4. 构建并启动
docker compose up -d --build

# 5. 访问
# http://localhost:8080  (内网/测试环境)
# https://your-domain.com (生产环境，需配置域名和 Caddyfile)
```

### 本地开发运行

```bash
# 1. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 安装系统依赖 (Ubuntu/Debian)
sudo apt-get update && sudo apt-get install -y \
  libjpeg-dev libpng-dev libwebp-dev zlib1g-dev \
  fontconfig fonts-dejavu-core fonts-noto-cjk libmagic1

# 4. 运行（测试环境无认证）
export AUTH_PASSWORD_HASH=""
python app.py

# 5. 访问 http://localhost:8080
```

---

## 📖 使用指南

### 单图处理
1. 点击或拖拽上传图片（支持 JPG/PNG/WebP/BMP/TIFF，≤20MB）
2. 调整参数：输出格式、压缩质量、最大尺寸
3. 配置水印：文字水印（支持动态变量）、图片水印、位置/透明度/字号/颜色
4. 点击「开始处理」→ 预览对比 → 下载结果

### 批量处理
1. 切换到「批量处理」标签页
2. 拖拽/点击上传多张图片（最多 50 张，单文件 ≤20MB）
2. 在「单图处理」页配置好参数（批量复用相同参数）
3. 点击「开始批量处理」→ 实时进度条 → 完成后一键下载 ZIP

### 水印模板
- 配置好参数后，点击「保存当前为模板」
- 支持导入/导出 JSON、一键应用、重命名/删除
- 内置演示模板：电商主图、个人博客、摄影版权

### REST API
```bash
# 单图处理
curl -X POST -F "file=@image.jpg" -F "quality=80" -F "watermark_text=@MyBrand" \
  http://localhost:8080/process

# 批量处理（返回 JSON 列表）
curl -X POST -F "files=@img1.jpg" -F "files=@img2.jpg" -F "quality=80" \
  http://localhost:8080/batch

# 批量处理 + 返回 ZIP
curl -X POST -F "files=@img1.jpg" -F "files=@img2.jpg" -F "quality=80" \
  http://localhost:8080/batch/zip -o result.zip
```

完整 API 文档见 [docs/API.md](docs/API.md)

---

## 🐳 生产环境部署

### 前置要求
- 域名 1 个（已实名备案，如在中国大陆）
- 云服务器 1 台（公网 IP，建议 2C2G 以上）
- DNS 解析：域名 A 记录 → 服务器公网 IP
- 开放端口：80、443（云厂商安全组/防火墙）

### 部署步骤

```bash
# 1. 生成认证凭据
python generate_auth.py
# 输入用户名/密码 → 得到 AUTH_PASSWORD_HASH

# 2. 创建生产环境配置
cp .env.example .env
# 编辑 .env，必须填入 AUTH_PASSWORD_HASH

# 3. 配置域名（编辑 Caddyfile，将 your-domain.com 替换为真实域名）
vim Caddyfile

# 4. 一键部署
chmod +x deploy.sh
./deploy.sh
```

### 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `AUTH_USERNAME` | `admin` | Basic Auth 用户名 |
| `AUTH_PASSWORD_HASH` | `""` | **Basic Auth 密码哈希（留空关闭认证）** |
| `RATE_LIMIT_DEFAULT` | `200/h;50/min` | 全局限流 |
| `RATE_LIMIT_PROCESS` | `30/min;10/s` | 处理接口限流 |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis 连接地址 |
| `FILE_MAX_AGE_HOURS` | `1` | 临时文件最大保留小时数 |
| `LOG_LEVEL` | `INFO` | 日志级别 |
| `TZ` | `Asia/Shanghai` | 时区 |

---

## 📁 项目结构

```
image-watermark-web/
├── .github/workflows/ci.yml      # CI/CD
├── .github/dependabot.yml        # 依赖自动更新
├── .gitignore
├── Dockerfile
├── docker-compose.yml            # 开发/测试环境
├── docker-compose.prod.yml       # 生产环境
├── Caddyfile                     # 自动 HTTPS 反代
├── requirements.txt
├── pyproject.toml                # 工具配置
├── Makefile                      # 常用命令
├── app.py                        # Flask 主应用
├── templates/
│   └── index.html                # 前端页面
├── static/                       # 静态资源
├── docs/
│   ├── DESIGN.md                 # 设计规范
│   ├── API.md                    # API 文档
│   └── DEPLOY.md                 # 部署指南
├── docs/                         # 文档目录
├── data/                         # 数据持久化
├── logs/                         # 日志目录
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── .env.example
├── deploy.sh                     # 一键部署脚本
└── generate_auth.py              # 密码哈希生成工具
```

---

## 🛠️ 开发指南

### 本地开发环境

```bash
# 1. Fork/Clone 仓库
git clone https://github.com/yourname/image-watermark-web.git
cd image-watermark-web

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装开发依赖
pip install -r requirements.txt
pip install pytest pytest-cov black ruff mypy pre-commit

# 4. 安装 pre-commit 钩子
pre-commit install

# 5. 运行测试
pytest -v --cov=app

# 6. 代码格式化
black app.py templates/
ruff check app.py
mypy app.py
```

### 代码规范

| 工具 | 配置文件 | 用途 |
|------|----------|------|
| Black | `pyproject.toml` | 代码格式化 |
| Ruff | `pyproject.toml` | 快速 Lint |
| MyPy | `pyproject.toml` | 类型检查 |
| Pre-commit | `.pre-commit-config.yaml` | 提交前检查 |

---

## 📚 文档

| 文档 | 说明 |
|------|------|
| [DESIGN.md](docs/DESIGN.md) | 设计规范（配色、布局、动效、组件、无障碍） |
| [API.md](docs/API.md) | REST API 完整文档（OpenAPI 3.0） |
| [DEPLOY.md](docs/DEPLOY.md) | 部署指南（Docker、K8s、Cloudflare、Fly.io） |
| [CHANGELOG.md](CHANGELOG.md) | 版本变更记录 |

---

## 🤝 贡献指南

欢迎 Issue 和 PR！

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feat/amazing-feature`
3. 提交变更：`git commit -m 'Add amazing feature'`
4. 推送分支：`git push origin feat/amazing-feature`
5. 发起 Pull Request

### 提交规范

遵循 [Conventional Commits](https://www.conventionalcommits.org/)：

```
feat: 添加批量 ZIP 下载功能
fix: 修复批量处理时水印位置偏移
docs: 更新 API 文档
refactor: 重构水印渲染逻辑
```

---

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE)

---

## 🙏 致谢

- [Flask](https://flask.palletsprojects.com/) - 微框架
- [Pillow](https://python-pillow.org/) - 图像处理
- [Caddy](https://caddyserver.com/) - 自动 HTTPS 服务器
- [Tailwind CSS](https://tailwindcss.com/) - 实用优先 CSS 框架
- [Alpine.js](https://alpinejs.dev/) - 轻量响应式框架
- [Lucide](https://lucide.dev/) - 精美图标库
- [Pillow](https://python-pillow.org/) - 图像处理
- [Flask-Limiter](https://flask-limiter.readthedocs.io/) - 限流扩展
- [structlog](https://www.structlog.org/) - 结构化日志

---

## 📞 支持与反馈

- **Issues**：[GitHub Issues](https://github.com/yourname/image-watermark-web/issues)
- **Discussions**：[GitHub Discussions](https://github.com/yourname/image-watermark-web/discussions)
- **Security**：发现安全漏洞请发邮件至 security@yourdomain.com

---

> **提示**：本项目持续迭代中，建议 Star/Fork 关注更新。生产环境使用前请务必阅读 [DEPLOY.md](docs/DEPLOY.md) 并完成安全配置清单。