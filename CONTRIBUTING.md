# 贡献指南

感谢你对 **图片水印工箱** 的关注与贡献！🎉

---

## 🚀 快速开始

### 环境准备
```bash
# 1. Fork 本仓库到你的 GitHub
# 2. 克隆你的 Fork
git clone https://github.com/your-username/image-watermark-web.git
cd image-watermark-web

# 3. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 4. 安装开发依赖
pip install -r requirements.txt
pip install pytest pytest-cov black ruff mypy pre-commit

# 5. 安装 pre-commit 钩子
pre-commit install

# 6. 运行测试验证环境
pytest -v --cov=app
```

### 开发工作流
```bash
# 1. 创建特性分支
git checkout -b feat/amazing-feature

# 2. 编写代码、添加测试
# ... 你的魔法代码 ...

# 3. 运行代码检查
black app.py templates/
ruff check app.py
mypy app.py

# 4. 运行测试
pytest -v --cov=app --cov-report=term-missing

# 5. 提交变更 (遵循 Conventional Commits)
git add .
git commit -m 'feat: 添加批量 ZIP 下载功能'

# 6. 推送分支
git push origin feat/amazing-feature

# 7. 发起 Pull Request
```

---

## 📋 代码规范

### Python 代码风格
| 工具 | 配置 | 用途 |
|------|------|------|
| **Black** | `pyproject.toml` | 代码格式化 (行长 100) |
| **Ruff** | `pyproject.toml` | 快速 Lint + 导入排序 |
| **MyPy** | `pyproject.toml` | 静态类型检查 |
| **Pytest** | `pyproject.toml` | 单元/集成测试 |

### 代码提交规范
遵循 [Conventional Commits](https://www.conventionalcommits.org/zh-hans/v1.0.0/)：

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**类型 (type)**:
| 类型 | 说明 | 示例 |
|------|------|------|
| `feat` | 新功能 | `feat: 添加批量 ZIP 下载` |
| `fix` | Bug 修复 | `fix: 修复批量处理水印位置偏移` |
| `docs` | 文档更新 | `docs: 更新 API 文档` |
| `style` | 代码格式 (不影响逻辑) | `style: 统一缩进为 4 空格` |
| `refactor` | 重构 (非新增/修复) | `refactor: 重构水印渲染逻辑` |
| `perf` | 性能优化 | `perf: 批量处理并发优化` |
| `test` | 测试相关 | `test: 增加批量处理单元测试` |
| `chore` | 构建/工具/依赖更新 | `chore: 升级 Pillow 到 10.4` |
| `revert` | 回滚提交 | `revert: 撤销 "feat: 添加模板导入"` |

**示例**:
```
feat(batch): 添加批量 ZIP 打包下载功能

- 新增 POST /batch/zip 接口，支持内存流式打包
- 前端新增批量处理进度条、ZIP 下载按钮
- 单次最多支持 50 张图片，自动清理临时文件

Closes #42
```

### 分支命名规范
| 前缀 | 用途 | 示例 |
|------|------|------|
| `feat/` | 新功能 | `feat/batch-zip-download` |
| `fix/` | Bug 修复 | `fix/watermark-position-offset` |
| `docs/` | 文档更新 | `docs/api-documentation` |
| `refactor/` | 代码重构 | `refactor/watermark-renderer` |
| `test/` | 测试相关 | `test/batch-processing` |
| `chore/` | 构建/工具 | `chore/update-dependencies` |

---

## 🧪 测试规范

### 测试分类
| 类型 | 目录 | 命名 | 覆盖率要求 |
|------|------|------|------------|
| 单元测试 | `tests/unit/` | `test_*.py` | > 90% |
| 集成测试 | `tests/integration/` | `test_*_integration.py` | 关键路径 100% |
| E2E 测试 | `tests/e2e/` | `test_*_e2e.py` | 核心流程 |

### 运行测试
```bash
# 运行所有测试
pytest -v --cov=app --cov-report=term-missing --cov-report=html

# 仅运行单元测试
pytest tests/unit -v

# 仅运行集成测试
pytest tests/integration -v

# 监听模式 (开发时)
pytest-watch
```

### 编写测试示例
```python
# tests/unit/test_watermark.py
import pytest
from app import add_text_watermark, add_image_watermark
from PIL import Image

class TestTextWatermark:
    def test_add_text_watermark_basic(self):
        img = Image.new('RGB', (800, 600), 'white')
        result = add_text_watermark(img, 'Test', 'bottom-right', 0.5, 36, 'white')
        assert result.mode == 'RGBA'
        assert result.size == (800, 600)

    @pytest.mark.parametrize("position", [
        'top-left', 'top-right', 'bottom-left', 'bottom-right', 'center', 'tile'
    ])
    def test_all_positions(self, position):
        img = Image.new('RGB', (400, 300), 'white')
        result = add_text_watermark(img, 'Test', position, 0.5, 20, 'black')
        assert result.size == (400, 300)

class TestImageWatermark:
    def test_add_image_watermark_scale(self):
        base = Image.new('RGB', (800, 600), 'white')
        wm = Image.new('RGBA', (200, 100), (255, 0, 0, 128))
        result = add_image_watermark(base, wm, 'center', 0.5, 0.2)
        assert result.size == (800, 600)
```

---

## 🔧 开发工具配置

### pyproject.toml 关键配置
```toml
[tool.black]
line-length = 100
target-version = ['py311']
include = '\.pyi?$'

[tool.ruff]
line-length = 100
target-version = "py311"
select = ["E", "F", "I", "W", "UP", "B", "C4", "T20"]
ignore = ["E501"]  # Black 处理行长

[tool.mypy]
python_version = "3.11"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
strict_equality = true

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = "-v --strict-markers --strict-config"
```

### Pre-commit 配置
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 24.1.1
    hooks:
      - id: black
        language_version: python3.11

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.0
    hooks:
      - id: ruff
        args: [--fix]

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.8.0
    hooks:
      - id: mypy
        additional_dependencies: [types-requests, types-PyYAML]

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-toml
```

---

## 🔄 Pull Request 检查清单

提交 PR 前请自查：

- [ ] **代码规范**: `black`、`ruff`、`mypy` 全通过
- [ ] **测试通过**: `pytest` 所有测试通过，覆盖率未下降
- [ ] **文档同步**: README/API 文档/CHANGELOG 已更新
- [ ] **提交规范**: 符合 Conventional Commits，每个提交单一职责
- [ ] **分支整洁**: 无 fixup/commit 修正，必要时 rebase/squash
- [ ] **无破坏性变更**: 或已在 PR 描述中说明 Breaking Changes
- [ ] **测试覆盖**: 新功能有对应测试，覆盖率未下降
- [ ] **文档完善**: 公开 API 有 docstring，复杂逻辑有注释

### PR 模板
```markdown
## 📝 变更描述
简述本 PR 做了什么、解决了什么问题。

## 🔗 关联 Issue
Closes #123

## 🧪 测试情况
- [ ] 单元测试通过
- [ ] 集成测试通过
- [ ] 手动验证通过

## 📸 截图/录屏 (如涉及 UI 变更)
| 变更前 | 变更后 |
|--------|--------|
| ![before](url) | ![after](url) |

## ⚠️ Breaking Changes
无 / 详见下文：
- 变更了 XX 接口参数格式...
- 移除了 XX 废弃功能...

## ✅ 检查清单
- [ ] 代码规范通过
- [ ] 测试全部通过
- [ ] 文档已更新
- [ ] CHANGELOG 已更新
- [ ] 无敏感信息泄露
```

---

## 🏷️ 版本发布流程 (仅维护者)

```bash
# 1. 更新版本号
# pyproject.toml / Dockerfile / README.md 版本号

# 2. 更新 CHANGELOG.md
# 将 [Unreleased] 改为 [v0.2.0] - 2027-01-15

# 3. 创建标签并推送
git tag -a v0.2.0 -m "Release v0.2.0"
git push origin main --tags

# 3. GitHub Actions 自动:
# - 运行完整测试套件
# - 构建 Docker 镜像推送到 GHCR
# - 生成 GitHub Release (从 CHANGELOG 提取)
# - 发布 PyPI 包 (如配置)
```

---

## 🤝 行为准则

本项目采用 [Contributor Covenant](https://www.contributor-covenant.org/zh-CN/version/2/1/code_of_conduct/) 行为准则。参与即表示同意遵守。

**核心原则**:
- 尊重所有贡献者，无论经验水平
- 接受建设性批评，拒绝人身攻击
- 关注技术讨论，而非个人偏好
- 包容多样性，打造友好社区

---

## 📞 获取帮助

- **开发问题**: [GitHub Discussions](https://github.com/yourname/image-watermark-web/discussions)
- **Bug 报告**: [GitHub Issues](https://github.com/yourname/image-watermark-web/issues) (使用模板)
- **安全漏洞**: 发邮件至 security@yourdomain.com (请勿公开 Issue)
- **实时交流**: Discord/Slack (如有)

---

> **谢谢您的贡献！** 每一行代码、每一次修正、每一份文档都让项目变得更好。❤️