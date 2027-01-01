# 更新日志

本项目遵循 [语义化版本](https://semver.org/lang/zh-CN/) 和 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 规范。

---

## [0.1.0] - 2027-01-01

### 🎉 首个发布版本

#### ✨ 新增功能
- **单图处理**: 支持 JPG/PNG/WebP/BMP/TIFF 格式，压缩质量 10-100% 可调，最大尺寸限制
- **批量处理**: 支持最多 50 张图片并发处理，实时进度条，一键 ZIP 打包下载
- **文字水印**: 自定义文字、9 种位置、字体/颜色/透明度/平铺全图
- **图片水印**: 上传 PNG/透明图、缩放比例 5%-50%、9 种位置、透明度可调
- **动态变量**: 支持 `{date}` `{time}` `{filename}` `{username}` `{width}x{height}` 等占位符
- **二维码水印**: 链接/文本生成 QR 码、多级纠错 (L/M/Q/H)、自定义前景/背景色
- **水印模板**: 保存/加载/导入导出/重命名/删除，一键应用常用配置
- **EXIF 选项**: 保留全部 / 仅保留方向 / 全部剥离 / 自定义标签写入
- **REST API**: 标准化接口，支持单图、批量、批量 ZIP 三种模式
- **暗黑模式**: 系统跟随/手动切换，代码块 Monokai 深色主题

#### 🛡️ 安全特性
- HTTP Basic Auth 认证（可选关闭）
- Flask-Limiter + Redis 限流防刷
- python-magic 双重 MIME 类型验证
- secure_filename 防路径遍历
- 参数边界校验（质量、字体、透明度、缩放、文本长度）
- 临时文件自动清理（默认 1 小时过期，5 分钟扫描一次）
- 结构化 JSON 审计日志

#### 🎨 界面体验
- Tailwind CSS + Alpine.js 轻量响应式框架
- 浅色/深色主题切换，系统偏好自动跟随
- Monokai 暗色主题代码高亮
- Toast 提示、加载骨架屏、进度条、模态框动画
- 响应式布局：移动端单列、平板双列、桌面三列
- 无障碍支持：键盘导航、语义化 HTML、ARIA、颜色对比度

#### 🐳 部署运维
- Docker 多阶段构建，非 root 用户运行
- Gunicorn 4 worker 生产级 WSGI
- Caddy 自动 HTTPS + 自动证书续期
- Redis 限流存储 + 资源限制 (CPU 1核/内存 512MB)
- 健康检查 + 自动重启
- 一键部署脚本 `deploy.sh`
- 多平台部署支持：VPS、Cloudflare Tunnel、Fly.io、Railway、K8s、Cloud Run

#### 📚 文档体系
- `README.md` - 项目简介、快速开始、功能矩阵、部署、API 链接
- `docs/DESIGN.md` - 设计规范（配色、布局、动效、组件、无障碍）
- `docs/API.md` - REST API 完整文档（OpenAPI 3.0 风格）
- `docs/DEPLOY.md` - 部署指南（VPS、Cloudflare Tunnel、Fly.io、Railway、K8s、Cloud Run）
- `CHANGELOG.md` - 版本变更记录
- `CONTRIBUTING.md` - 贡献指南

#### 🛠️ 开发工程化
- `pyproject.toml` 配置 Black/Ruff/MyPy/Pytest
- Pre-commit 钩子自动格式化/检查
- GitHub Actions CI/CD (lint, test, build, docker push)
- Dependabot 自动依赖更新
- 语义化版本 + Conventional Commits

---

## 🗺️ 路线图

### v0.2.0 (规划中)
- [ ] 图片预处理：裁剪、旋转、翻转、滤镜
- [ ] 自定义字体上传 (TTF/OTF)
- [ ] Webhook 回调支持
- [ ] API Key 管理界面
- [ ] Prometheus `/metrics` 指标暴露
- [ ] 多语言 (i18n) 支持

### v0.3.0 (规划中)
- [ ] 用户系统 + 团队/配额隔离
- [ ] 管理后台 (用户/模板/统计)
- [ ] 审计日志查询界面
- [ ] S3/OSS/COS/R2 云存储直传/回源

### v1.0.0 (长期目标)
- [ ] 稳定 API (v1.0)
- [ ] 完整测试覆盖 (>90%)
- [ ] 完整文档站点 (VitePress)
- [ ] 插件系统架构

---

## 📝 版本发布流程

1. 更新 `CHANGELOG.md` (Unreleased → 版本号)
2. 更新 `pyproject.toml` / `Dockerfile` 版本号
3. `git tag -a v0.1.0 -m "Release v0.1.0"`
4. `git push origin main --tags`
5. GitHub Actions 自动构建 Docker 镜像推送到 GHCR
6. GitHub Release 自动生成 (从 CHANGELOG 提取)