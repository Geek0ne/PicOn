#!/bin/bash
# 生产环境部署脚本
# 使用：chmod +x deploy.sh && ./deploy.sh

set -e

echo "🚀 图片水印系统 - 生产环境部署"
echo "================================"

# 检查 .env 文件
if [ ! -f .env ]; then
    echo "❌ 未找到 .env 文件"
    echo "请先复制 .env.example 为 .env 并填入配置："
    echo "  cp .env.example .env"
    echo "  # 编辑 .env，必须设置 AUTH_PASSWORD_HASH"
    echo "  # 生成方法：python generate_auth.py"
    exit 1
fi

# 加载环境变量
source .env

# 检查关键配置
if [ -z "$AUTH_PASSWORD_HASH" ] || [ "$AUTH_PASSWORD_HASH" = "pbkdf2:sha256:600000$..." ]; then
    echo "❌ AUTH_PASSWORD_HASH 未设置或使用默认值"
    echo "请运行：python generate_auth.py"
    echo "将生成的哈希值填入 .env"
    exit 1
fi

# 检查域名配置
if grep -q "your-domain.com" Caddyfile; then
    echo "⚠️  Caddyfile 中仍使用示例域名 your-domain.com"
    echo "请编辑 Caddyfile，将 your-domain.com 替换为你的真实域名"
    read -p "是否继续？(y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 创建必要目录
mkdir -p data/uploads data/outputs logs/caddy

# 设置权限
chown -R 1000:1000 data/ 2>/dev/null || true

echo "📦 构建并启动服务..."
docker compose -f docker-compose.prod.yml up -d --build

echo "⏳ 等待服务就绪..."
sleep 10

# 健康检查
for i in {1..30}; do
    if curl -sf http://localhost:8080/health >/dev/null 2>&1; then
        echo "✅ 后端服务就绪"
        break
    fi
    echo "等待后端启动... ($i/30)"
    sleep 2
done

if curl -sf http://localhost/health >/dev/null 2>&1; then
    echo "✅ Caddy 反代就绪 (HTTP)"
else
    echo "⚠️  Caddy 可能还在申请证书，请稍后检查"
fi

echo ""
echo "🎉 部署完成！"
echo "================================"
echo "访问地址："
echo "  HTTPS: https://your-domain.com (需配置域名解析)"
echo "  HTTP:  http://<服务器IP> (仅内网/测试)"
echo ""
echo "常用命令："
echo "  查看日志: docker compose -f docker-compose.prod.yml logs -f"
echo "  重启服务: docker compose -f docker-compose.prod.yml restart"
echo "  停止服务: docker compose -f docker-compose.prod.yml down"
echo "  更新代码: ./deploy.sh"