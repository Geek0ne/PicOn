#!/usr/bin/env python3
"""
生成 Basic Auth 密码哈希
运行：python generate_auth.py
输入用户名和密码，输出可用于 AUTH_PASSWORD_HASH 环境变量的哈希值
"""
from werkzeug.security import generate_password_hash

username = input("用户名: ").strip()
password = input("密码: ").strip()

if not username or not password:
    print("用户名和密码不能为空")
    exit(1)

hash_value = generate_password_hash(password)
print(f"\nAUTH_USERNAME={username}")
print(f"AUTH_PASSWORD_HASH={hash_value}")
print("\n将上面两行加入 docker-compose.prod.yml 的 environment 环境变量中，或在 .env 文件中设置。")