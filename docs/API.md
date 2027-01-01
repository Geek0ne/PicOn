# API 文档 v0.1

> 图片水印工箱 - REST API 接口文档

**Base URL**: `http://localhost:8080` (开发) / `https://your-domain.com` (生产)

**认证方式**: HTTP Basic Auth (生产环境必需，开发环境可通过 `AUTH_PASSWORD_HASH=""` 关闭)

**内容类型**: `multipart/form-data`

**限流策略**:
- 全局: 200 次/小时，50 次/分钟
- 单图处理: 30 次/分钟，10 次/秒
- 批量处理: 10 次/分钟
- 批量 ZIP: 5 次/分钟

---

## 📋 接口概览

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 健康检查 | GET | `/health` | 服务状态检查 |
| 单图处理 | POST | `/process` | 单张图片压缩+水印 |
| 批量处理 | POST | `/batch` | 多图处理，返回 JSON 列表 |
| 批量打包 | POST | `/batch/zip` | 批量处理+返回 ZIP |
| 文件下载 | GET | `/download/<filename>` | 下载处理后的文件 |

---

## 🏥 健康检查

### GET `/health`

**响应示例**:
```json
{
  "status": "ok",
  "timestamp": "2027-01-01T04:44:21.343238"
}
```

---

## 🖼️ 单图处理

### POST `/process`

**请求参数** (`multipart/form-data`):

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `file` | file | ✅ | - | 上传图片文件 |
| `quality` | int | ❌ | 80 | 压缩质量 10-100 |
| `format` | string | ❌ | JPEG | 输出格式: JPEG/PNG/WEBP |
| `max_width` | int | ❌ | - | 最大宽度 (px) |
| `max_height` | int | ❌ | - | 最大高度 (px) |
| `watermark_text` | string | ❌ | "" | 文字水印内容 |
| `wm_position` | string | ❌ | bottom-right | 水印位置 |
| `wm_opacity` | float | ❌ | 0.5 | 透明度 0-1 |
| `wm_font_size` | int | ❌ | 36 | 字体大小 12-200 |
| `wm_color` | string | ❌ | white | 颜色: white/black/red/blue/green |
| `watermark_image` | file | ❌ | - | 图片水印文件 |
| `wm_scale` | float | ❌ | 0.2 | 图片水印缩放 0.05-0.5 |

**水印位置枚举**:
- `top-left` - 左上角
- `top-right` - 右上角
- `bottom-left` - 左下角
- `bottom-right` - 右下角 (默认)
- `center` - 居中
- `tile` - 平铺全图

**动态变量** (可在 `watermark_text` 中使用):
| 变量 | 说明 |
|------|------|
| `{date}` | 日期 YYYY-MM-DD |
| `{time}` | 时间 HH:MM:SS |
| `{datetime}` | 日期时间 YYYY-MM-DD HH:MM:SS |
| `{filename}` | 原文件名(不含扩展名) |
| `{username}` | 当前用户名 |
| `{width}x{height}` | 原图尺寸 |
| `{filesize}` | 文件大小 |
| `{exif:Model}` | 相机型号 (需 EXIF) |
| `{exif:DateTime}` | 拍摄时间 (需 EXIF) |
| `{random:N}` | N 位随机数 |
| `{seq}` | 序号 |

**成功响应** (200):
```json
{
  "success": true,
  "download_url": "/download/watermarked_a1b2c3d4.jpg",
  "original_size": 122126,
  "compressed_size": 130541,
  "compression_ratio": 6.9,
  "filename": "watermarked_a1b2c3d4.jpg"
}
```

**错误响应**:
```json
// 400 - 参数错误
{"error": "不支持的文件格式"}

// 401 - 认证失败
{"error": "Authentication required"}

// 413 - 文件过大
{"error": "文件大小不能超过 20MB"}

// 429 - 限流
{"error": "Rate limit exceeded"}

// 500 - 服务器错误
{"error": "处理失败，请稍后重试"}
```

**cURL 示例**:
```bash
# 基础用法
curl -X POST -F "file=@photo.jpg" \
  http://localhost:8080/process

# 完整参数
curl -X POST \
  -F "file=@photo.jpg" \
  -F "quality=85" \
  -F "format=WEBP" \
  -F "max_width=1920" \
  -F "watermark_text=© {username} {date}" \
  -F "wm_position=bottom-right" \
  -F "wm_opacity=0.6" \
  -F "wm_font_size=40" \
  -F "wm_color=white" \
  http://localhost:8080/process

# 带图片水印
curl -X POST \
  -F "file=@photo.jpg" \
  -F "watermark_image=@logo.png" \
  -F "wm_scale=0.15" \
  -F "wm_opacity=0.8" \
  http://localhost:8080/process
```

---

## 📦 批量处理 (JSON 返回)

### POST `/batch`

**请求参数** (`multipart/form-data`):

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `files` | file[] | ✅ | 多个图片文件 (最多 50 张) |
| 其他参数 | 同上 | ❌ | 同单图处理，应用于所有图片 |

**注意**: `watermark_image` 为可选，作为所有图片的公共水印图片

**成功响应** (200):
```json
{
  "success": true,
  "total": 3,
  "success_count": 2,
  "failed_count": 1,
  "results": [
    {
      "filename": "watermarked_a1b2c3d4.jpg",
      "download_url": "/download/watermarked_a1b2c3d4.jpg",
      "original_name": "photo1.jpg",
      "success": true
    },
    {
      "filename": "watermarked_e5f6g7h8.jpg",
      "download_url": "/download/watermarked_e5f6g7h8.jpg",
      "original_name": "photo2.jpg",
      "success": true
    },
    {
      "filename": "photo3.png",
      "success": false,
      "error": "不支持的文件格式"
    }
  ]
}
```

**cURL 示例**:
```bash
curl -X POST \
  -F "files=@photo1.jpg" \
  -F "files=@photo2.jpg" \
  -F "files=@photo3.png" \
  -F "quality=80" \
  -F "format=JPEG" \
  -F "watermark_text=© {username} {date}" \
  -F "wm_position=bottom-right" \
  -F "wm_opacity=0.5" \
  http://localhost:8080/batch
```

---

## 📦 批量处理 + ZIP 打包

### POST `/batch/zip`

**请求参数**: 同 `/batch`

**成功响应**: 直接返回 ZIP 文件流下载

**响应头**:
```
Content-Type: application/zip
Content-Disposition: attachment; filename="watermark_batch_a1b2c3d4.zip"
```

**错误响应** (JSON):
```json
{"error": "没有成功处理的文件"}
```

**cURL 示例**:
```bash
# 下载 ZIP
curl -X POST \
  -F "files=@photo1.jpg" \
  -F "files=@photo2.jpg" \
  -F "quality=80" \
  -F "watermark_text=@MyBrand" \
  http://localhost:8080/batch/zip -o result.zip

# 带水印图片
curl -X POST \
  -F "files=@photo1.jpg" \
  -F "files=@photo2.jpg" \
  -F "watermark_image=@logo.png" \
  -F "wm_scale=0.15" \
  -F "wm_opacity=0.8" \
  http://localhost:8080/batch/zip -o result.zip
```

---

## 📥 文件下载

### GET `/download/<filename>`

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| `filename` | string | 文件名 (需 URL 编码) |

**成功响应**: 文件流下载

**错误响应** (404):
```json
{"error": "文件不存在"}
```

**cURL 示例**:
```bash
curl -O -J http://localhost:8080/download/watermarked_a1b2c3d4.jpg
```

---

## ❌ 错误码对照表

| HTTP 状态码 | 错误码 | 说明 | 处理建议 |
|------------|--------|------|----------|
| 400 | `INVALID_FILE` | 文件格式不支持/为空 | 检查文件类型和大小 |
| 400 | `INVALID_MIME` | 文件内容不匹配扩展名 | 确保文件未损坏/伪造 |
| 400 | `FILE_TOO_LARGE` | 文件超过 20MB | 压缩图片或分批上传 |
| 401 | `UNAUTHORIZED` | 认证失败/未提供凭据 | 检查 Basic Auth 凭据 |
| 413 | `PAYLOAD_TOO_LARGE` | 请求体过大 | 减少单次上传数量 |
| 422 | `INVALID_PARAMS` | 参数值超出范围 | 检查参数范围文档 |
| 429 | `RATE_LIMITED` | 请求过于频繁 | 指数退避重试 |
| 500 | `INTERNAL_ERROR` | 服务器内部错误 | 重试或联系管理员 |
| 503 | `SERVICE_UNAVAILABLE` | 服务暂不可用 | 稍后重试 |

---

## 🔒 认证说明

### Basic Auth
```
Authorization: Basic base64(username:password)
```

**生成密码哈希**:
```bash
python generate_auth.py
# 输入用户名/密码 → 输出 AUTH_PASSWORD_HASH
```

**关闭认证** (仅开发/测试环境):
```bash
export AUTH_PASSWORD_HASH=""
# 或在 .env 中设置 AUTH_PASSWORD_HASH=
```

---

## 📝 请求示例汇总

### Python (requests)
```python
import requests

# 单图处理
with open('photo.jpg', 'rb') as f:
    resp = requests.post(
        'http://localhost:8080/process',
        files={'file': f},
        data={
            'quality': '85',
            'format': 'WEBP',
            'watermark_text': '© MyBrand {date}',
            'wm_position': 'bottom-right',
            'wm_opacity': '0.6',
            'wm_font_size': '40',
            'wm_color': 'white',
        },
        auth=('admin', 'password')  # Basic Auth
    )
print(resp.json())
```

### JavaScript (Fetch)
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('quality', '85');
formData.append('format', 'WEBP');
formData.append('watermark_text', '© MyBrand {date}');

const resp = await fetch('http://localhost:8080/process', {
  method: 'POST',
  body: formData,
  headers: {
    'Authorization': 'Basic ' + btoa('admin:password')
  }
});
const result = await resp.json();
```

### Node.js (axios)
```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

const form = new FormData();
form.append('file', fs.createReadStream('photo.jpg'));
form.append('quality', '85');
form.append('format', 'WEBP');
form.append('watermark_text', '© MyBrand {date}');

const resp = await axios.post('http://localhost:8080/process', form, {
  headers: {
    ...form.getHeaders(),
    'Authorization': 'Basic ' + Buffer.from('admin:password').toString('base64')
  }
});
```

---

## 📊 速率限制响应头

成功响应包含以下头信息：
```
X-RateLimit-Limit: 30
X-RateLimit-Remaining: 29
X-RateLimit-Reset: 1704067200
Retry-After: 60  (仅在 429 时返回)
```

---

## 🔄 版本控制

API 版本通过 URL 路径前缀区分 (当前 v1 隐式)：
- 当前: `/process`, `/batch`, `/batch/zip`
- 未来: `/v1/process`, `/v1/batch`, `/v2/process`...

破坏性变更将发布新版本号，旧版本维护 6 个月过渡期。

---

## 📞 技术支持

- API 问题: [GitHub Issues](https://github.com/yourname/image-watermark-web/issues)
- 安全漏洞: security@yourdomain.com
- 文档改进: PR 欢迎