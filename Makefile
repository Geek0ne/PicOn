# Makefile for Image Watermark Web
# 常用开发/部署命令封装

.PHONY: help install dev test lint format typecheck build run clean docker-build docker-run deploy

# 默认目标
.DEFAULT_GOAL := help

# 变量
PYTHON := python3
PIP := pip
DOCKER := docker
COMPOSE := docker compose
APP_NAME := image-watermark-web
VERSION := $(shell grep '^version' pyproject.toml | sed 's/.*"\(.*\)".*/\1/')

# 帮助信息
help:
	@echo "Image Watermark Web - 常用命令"
	@echo ""
	@echo "开发环境:"
	@echo "  make install       安装开发依赖"
	@echo "  make dev           启动开发服务器"
	@echo "  make test          运行测试"
	@echo "  make lint          代码检查"
	@echo "  make format        代码格式化"
	@echo "  make typecheck     类型检查"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build  构建镜像"
	@echo "  make docker-run    运行容器"
	@echo "  make docker-logs   查看日志"
	@echo "  make docker-stop   停止容器"
	@echo ""
	@echo "部署:"
	@echo "  make deploy        生产环境部署"
	@echo "  make deploy-prod   生产环境部署 (完整流程)"
	@echo ""
	@echo "维护:"
	@echo "  make clean         清理缓存和临时文件"
	@echo "  make version       显示版本号"

# ===========================================
# 开发环境
# ===========================================

install:
	@echo "📦 安装开发依赖..."
	$(PYTHON) -m pip install --upgrade pip
	$(PIP) install -r requirements.txt
	$(PIP) install -e ".[dev]"
	pre-commit install
	@echo "✅ 依赖安装完成"

dev:
	@echo "🚀 启动开发服务器..."
	AUTH_PASSWORD_HASH="" $(PYTHON) app.py

test:
	@echo "🧪 运行测试..."
	pytest -v --cov=app --cov-report=term-missing --cov-report=html

test-unit:
	@echo "🧪 运行单元测试..."
	pytest tests/unit -v

test-integration:
	@echo "🧪 运行集成测试..."
	pytest tests/integration -v

lint:
	@echo "🔍 代码检查..."
	ruff check app.py
	mypy app.py

format:
	@echo "🎨 代码格式化..."
	black app.py templates/
	ruff check --fix app.py

typecheck:
	@echo "🔍 类型检查..."
	mypy app.py

check: lint typecheck test
	@echo "✅ 所有检查通过"

# ===========================================
# Docker
# ===========================================

docker-build:
	@echo "🐳 构建 Docker 镜像..."
	$(DOCKER) build -t $(APP_NAME):$(VERSION) -t $(APP_NAME):latest .

docker-run:
	@echo "🚀 启动容器..."
	$(COMPOSE) up -d

docker-run-prod:
	@echo "🚀 启动生产环境容器..."
	$(COMPOSE) -f docker-compose.prod.yml up -d --build

docker-logs:
	@echo "📋 查看日志..."
	$(COMPOSE) logs -f

docker-logs-prod:
	@echo "📋 查看生产环境日志..."
	$(COMPOSE) -f docker-compose.prod.yml logs -f

docker-stop:
	@echo "🛑 停止容器..."
	$(COMPOSE) down

docker-stop-prod:
	@echo "🛑 停止生产环境容器..."
	$(COMPOSE) -f docker-compose.prod.yml down

docker-restart:
	@echo "🔄 重启容器..."
	$(COMPOSE) restart

docker-clean:
	@echo "🧹 清理 Docker 资源..."
	$(DOCKER) system prune -f

# ===========================================
# 部署
# ===========================================

deploy:
	@echo "🚀 部署到生产环境..."
	./deploy.sh

deploy-prod:
	@echo "🚀 生产环境完整部署流程..."
	git pull origin main
	./deploy.sh
	@echo "✅ 部署完成"

# ===========================================
# 版本管理
# ===========================================

version:
	@echo "📦 当前版本: $(VERSION)"

bump-patch:
	@echo "📦 升级补丁版本..."
	@sed -i 's/version = "\([0-9]*\)\.\([0-9]*\)\.\([0-9]*\)"/version = "\1.\2.$(shell echo $$(($$(echo \3 | sed 's/.*"\([0-9]*\)".*/\1/') + 1)))" pyproject.toml
	@echo "✅ 版本已升级"

bump-minor:
	@echo "📦 升级次版本..."
	@sed -i 's/version = "\([0-9]*\)\.\([0-9]*\)\.\([0-9]*\)"/version = "\1.$(shell echo $$(($$(echo \2 | sed 's/.*"\([0-9]*\)".*/\1/') + 1))).0"/ pyproject.toml
	@echo "✅ 版本已升级"

bump-major:
	@echo "📦 升级主版本..."
	@sed -i 's/version = "\([0-9]*\)\.\([0-9]*\)\.\([0-9]*\)"/version = "$(shell echo $$(($$(echo \1 | sed 's/.*"\([0-9]*\)".*/\1/') + 1))).0.0"/ pyproject.toml
	@echo "✅ 版本已升级"

tag:
	@echo "🏷️ 创建标签..."
	git tag -a v$(VERSION) -m "Release v$(VERSION)"
	git push origin main --tags

# ===========================================
# 维护
# ===========================================

clean:
	@echo "🧹 清理缓存和临时文件..."
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache .coverage htmlcov
	rm -rf build dist *.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	@echo "✅ 清理完成"

clean-docker:
	@echo "🧹 清理 Docker 资源..."
	$(DOCKER) system prune -f
	@echo "✅ Docker 清理完成"

clean-all: clean clean-docker
	@echo "✅ 全部清理完成"

# ===========================================
# 数据库/缓存
# ===========================================

redis-cli:
	@echo "🔗 连接 Redis..."
	$(COMPOSE) exec redis redis-cli

redis-flush:
	@echo "🗑️ 清空 Redis..."
	$(COMPOSE) exec redis redis-cli FLUSHALL

# ===========================================
# 备份/恢复
# ===========================================

backup:
	@echo "💾 备份配置和数据..."
	tar -czf backup-$(shell date +%Y%m%d-%H%M%S).tar.gz \
		.env Caddyfile docker-compose.prod.yml data/ 2>/dev/null || true
	@echo "✅ 备份完成"

restore:
	@echo "📥 恢复备份..."
	@read -p "备份文件名: " file; \
	tar -xzf $$file && ./deploy.sh

# ===========================================
# 监控
# ===========================================

health:
	@echo "🏥 健康检查..."
	@curl -sf http://localhost:8080/health | jq .

stats:
	@echo "📊 容器资源使用..."
	$(DOCKER) stats --no-stream

# ===========================================
# Git 相关
# ===========================================

git-status:
	@echo "📋 Git 状态..."
	git status

git-log:
	@echo "📜 最近提交..."
	git log --oneline -20

git-diff:
	@echo "📝 变更差异..."
	git diff

# ===========================================
# 默认目标
# ===========================================

.DEFAULT_GOAL := help