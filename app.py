#!/usr/bin/env python3
"""
图片压缩添加水印 Web 系统 - 生产级安全版本
- 支持上传图片、调整压缩质量、添加文字/图片水印
- 安全特性：认证、限流、文件验证、审计日志、自动清理
"""

import os
import io
import uuid
import time
import logging
import structlog
import zipfile
from pathlib import Path
from functools import wraps
from datetime import datetime, timedelta

from flask import Flask, request, render_template, send_file, jsonify, url_for, g, Response
from PIL import Image, ImageDraw, ImageFont, ImageOps
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
import magic
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import redis


# ========== 配置 ==========
class Config:
    # 基础配置
    MAX_CONTENT_LENGTH = 20 * 1024 * 1024  # 20MB 限制
    UPLOAD_FOLDER = '/tmp/uploads'
    OUTPUT_FOLDER = '/tmp/outputs'
    ALLOWED_MIME_TYPES = {'image/png', 'image/jpeg', 'image/webp', 'image/bmp', 'image/tiff'}
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'bmp', 'tiff'}

    # 认证配置（生产环境请通过环境变量注入）
    AUTH_USERNAME = os.environ.get('AUTH_USERNAME', 'admin')
    AUTH_PASSWORD_HASH = os.environ.get('AUTH_PASSWORD_HASH', '')  # 生成后填入
    AUTH_ENABLED = bool(AUTH_PASSWORD_HASH)

    # 限流配置
    RATE_LIMIT_DEFAULT = os.environ.get('RATE_LIMIT_DEFAULT', '200 per hour;50 per minute')
    RATE_LIMIT_PROCESS = os.environ.get('RATE_LIMIT_PROCESS', '30 per minute;10 per second')

    # Redis（用于限流存储）
    REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')

    # 文件清理
    FILE_MAX_AGE_HOURS = int(os.environ.get('FILE_MAX_AGE_HOURS', '1'))
    CLEANUP_INTERVAL_SECONDS = int(os.environ.get('CLEANUP_INTERVAL_SECONDS', '300'))

    # 日志
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_JSON = os.environ.get('LOG_JSON', 'true').lower() == 'true'


# ========== 初始化 ==========
app = Flask(__name__)
app.config.from_object(Config)

# 确保目录存在
Path(app.config['UPLOAD_FOLDER']).mkdir(parents=True, exist_ok=True)
Path(app.config['OUTPUT_FOLDER']).mkdir(parents=True, exist_ok=True)

# 结构化日志
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer() if app.config['LOG_JSON'] else structlog.dev.ConsoleRenderer(),
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)
logger = structlog.get_logger()

# Redis 连接（限流存储）
try:
    redis_client = redis.from_url(app.config['REDIS_URL'], decode_responses=True)
    redis_client.ping()
    logger.info("redis_connected", url=app.config['REDIS_URL'])
except Exception as e:
    logger.warning("redis_unavailable_fallback_inmemory", error=str(e))
    redis_client = None

# 限流器
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=[app.config['RATE_LIMIT_DEFAULT']],
    storage_uri=app.config['REDIS_URL'] if redis_client else "memory://",
    strategy="fixed-window",
)


# ========== 认证装饰器 ==========
def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not app.config['AUTH_ENABLED']:
            return f(*args, **kwargs)

        auth = request.authorization
        if not auth or not check_password_hash(app.config['AUTH_PASSWORD_HASH'], auth.password):
            logger.warning("auth_failed", ip=get_remote_address(), username=auth.username if auth else None)
            return jsonify({'error': 'Authentication required'}), 401, {
                'WWW-Authenticate': 'Basic realm="Image Watermark Service"'
            }
        g.current_user = auth.username
        return f(*args, **kwargs)
    return decorated


# ========== 审计日志中间件 ==========
@app.before_request
def log_request():
    g.start_time = time.time()
    logger.info("request_start",
                method=request.method,
                path=request.path,
                ip=get_remote_address(),
                user_agent=request.headers.get('User-Agent', '')[:200],
                user=getattr(g, 'current_user', 'anonymous'))


@app.after_request
def log_response(response):
    duration = time.time() - g.start_time
    logger.info("request_end",
                method=request.method,
                path=request.path,
                status=response.status_code,
                duration_ms=round(duration * 1000, 2),
                ip=get_remote_address(),
                user=getattr(g, 'current_user', 'anonymous'))
    return response


# ========== 工具函数 ==========
def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def validate_mime_type(file_stream) -> bool:
    """使用 python-magic 验证真实 MIME 类型"""
    file_stream.seek(0)
    header = file_stream.read(8192)
    file_stream.seek(0)
    mime = magic.from_buffer(header, mime=True)
    return mime in app.config['ALLOWED_MIME_TYPES']


def cleanup_old_files():
    """清理过期文件"""
    now = time.time()
    max_age = app.config['FILE_MAX_AGE_HOURS'] * 3600
    cleaned = 0
    for folder in [app.config['UPLOAD_FOLDER'], app.config['OUTPUT_FOLDER']]:
        for file_path in Path(folder).iterdir():
            try:
                if file_path.is_file() and (now - file_path.stat().st_mtime) > max_age:
                    file_path.unlink()
                    cleaned += 1
            except Exception as e:
                logger.warning("cleanup_failed", file=str(file_path), error=str(e))
    if cleaned:
        logger.info("cleanup_completed", files_removed=cleaned)


def add_text_watermark(img, text, position, opacity, font_size, color):
    """添加文字水印"""
    if not text:
        return img

    watermark = Image.new('RGBA', img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(watermark)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
    except:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    positions = {
        'top-left': (10, 10),
        'top-right': (img.width - text_width - 10, 10),
        'bottom-left': (10, img.height - text_height - 10),
        'bottom-right': (img.width - text_width - 10, img.height - text_height - 10),
        'center': ((img.width - text_width) // 2, (img.height - text_height) // 2),
        'tile': (0, 0),
    }

    x, y = positions.get(position, positions['bottom-right'])

    color_map = {'white': (255, 255, 255), 'black': (0, 0, 0),
                 'red': (255, 0, 0), 'blue': (0, 0, 255), 'green': (0, 255, 0)}
    fill_color = color_map.get(color, (255, 255, 255))
    alpha = int(255 * opacity)
    fill_color = (*fill_color, alpha)

    if position == 'tile':
        for i in range(0, img.width, text_width + 50):
            for j in range(0, img.height, text_height + 50):
                draw.text((i, j), text, font=font, fill=fill_color)
    else:
        draw.text((x, y), text, font=font, fill=fill_color)

    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    return Image.alpha_composite(img, watermark)


def add_image_watermark(img, watermark_img, position, opacity, scale):
    """添加图片水印"""
    if watermark_img is None:
        return img

    wm_width = int(img.width * scale)
    wm_height = int(watermark_img.height * (wm_width / watermark_img.width))
    watermark_img = watermark_img.resize((wm_width, wm_height), Image.LANCZOS)

    if watermark_img.mode != 'RGBA':
        watermark_img = watermark_img.convert('RGBA')

    alpha = watermark_img.split()[-1]
    alpha = alpha.point(lambda x: int(x * opacity))
    watermark_img.putalpha(alpha)

    positions = {
        'top-left': (10, 10),
        'top-right': (img.width - wm_width - 10, 10),
        'bottom-left': (10, img.height - wm_height - 10),
        'bottom-right': (img.width - wm_width - 10, img.height - wm_height - 10),
        'center': ((img.width - wm_width) // 2, (img.height - wm_height) // 2),
    }

    x, y = positions.get(position, positions['bottom-right'])

    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    img.paste(watermark_img, (x, y), watermark_img)
    return img


def compress_image(img, quality, max_width=None, max_height=None, format='JPEG'):
    """压缩图片"""
    if max_width or max_height:
        img.thumbnail((max_width or img.width, max_height or img.height), Image.LANCZOS)

    if format == 'JPEG' and img.mode in ('RGBA', 'LA', 'P'):
        bg = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        bg.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
        img = bg
    elif format == 'PNG' and img.mode not in ('RGBA', 'RGB', 'L', 'P'):
        img = img.convert('RGBA')

    output = io.BytesIO()
    save_kwargs = {'quality': quality, 'optimize': True}
    if format == 'JPEG':
        save_kwargs['progressive'] = True
    img.save(output, format=format, **save_kwargs)
    output.seek(0)
    return output


# ========== 路由 ==========
@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'timestamp': datetime.utcnow().isoformat()})


@app.route('/')
@require_auth
def index():
    cleanup_old_files()  # 每次访问首页顺便清理
    return render_template('index.html')


@app.route('/process', methods=['POST'])
@require_auth
@limiter.limit(app.config['RATE_LIMIT_PROCESS'])
def process_image():
    """处理图片：压缩 + 水印"""
    request_id = uuid.uuid4().hex[:8]
    logger.info("process_start", request_id=request_id, user=getattr(g, 'current_user', 'anonymous'))

    try:
        # 文件检查
        if 'file' not in request.files:
            logger.warning("process_no_file", request_id=request_id)
            return jsonify({'error': '没有上传文件'}), 400

        file = request.files['file']
        if file.filename == '' or not allowed_file(file.filename):
            logger.warning("process_invalid_filename", request_id=request_id, filename=file.filename)
            return jsonify({'error': '不支持的文件格式'}), 400

        # MIME 类型验证（防绕过）
        if not validate_mime_type(file.stream):
            logger.warning("process_invalid_mime", request_id=request_id, filename=file.filename)
            return jsonify({'error': '文件内容不合法，仅支持图片文件'}), 400

        # 参数解析
        quality = max(10, min(100, int(request.form.get('quality', 80))))
        max_width = request.form.get('max_width', type=int)
        max_height = request.form.get('max_height', type=int)
        output_format = request.form.get('format', 'JPEG').upper()

        watermark_text = request.form.get('watermark_text', '')[:200]  # 限制长度
        wm_position = request.form.get('wm_position', 'bottom-right')
        wm_opacity = max(0.0, min(1.0, float(request.form.get('wm_opacity', 0.5))))
        wm_font_size = max(12, min(200, int(request.form.get('wm_font_size', 36))))
        wm_color = request.form.get('wm_color', 'white')

        wm_image_file = request.files.get('watermark_image')
        wm_scale = max(0.05, min(0.5, float(request.form.get('wm_scale', 0.2))))

        # 处理图片
        file.stream.seek(0)
        img = Image.open(file.stream)
        img = ImageOps.exif_transpose(img)
        original_size = len(file.stream.read())
        file.stream.seek(0)

        # 文字水印
        if watermark_text:
            img = add_text_watermark(img, watermark_text, wm_position, wm_opacity, wm_font_size, wm_color)

        # 图片水印
        if wm_image_file and wm_image_file.filename != '' and allowed_file(wm_image_file.filename):
            if validate_mime_type(wm_image_file.stream):
                wm_img = Image.open(wm_image_file.stream)
                img = add_image_watermark(img, wm_img, wm_position, wm_opacity, wm_scale)
            else:
                logger.warning("process_watermark_invalid_mime", request_id=request_id)

        # 压缩输出
        output = compress_image(img, quality, max_width, max_height, output_format)
        compressed_size = output.getbuffer().nbytes

        ext = 'jpg' if output_format == 'JPEG' else output_format.lower()
        filename = f"watermarked_{uuid.uuid4().hex[:8]}.{ext}"
        output_path = Path(app.config['OUTPUT_FOLDER']) / filename

        with open(output_path, 'wb') as f:
            f.write(output.getvalue())

        logger.info("process_success",
                    request_id=request_id,
                    original_size=original_size,
                    compressed_size=compressed_size,
                    ratio=round((1 - compressed_size / original_size) * 100, 1) if original_size > 0 else 0,
                    filename=filename)

        return jsonify({
            'success': True,
            'download_url': url_for('download_file', filename=filename),
            'original_size': original_size,
            'compressed_size': compressed_size,
            'compression_ratio': round((1 - compressed_size / original_size) * 100, 1) if original_size > 0 else 0,
            'filename': filename
        })

    except Exception as e:
        logger.error("process_error", request_id=request_id, error=str(e), exc_info=True)
        return jsonify({'error': '处理失败，请稍后重试'}), 500


@app.route('/batch', methods=['POST'])
@require_auth
@limiter.limit('10 per minute')
def batch_process():
    """批量处理图片"""
    request_id = uuid.uuid4().hex[:8]
    logger.info("batch_start", request_id=request_id, user=getattr(g, 'current_user', 'anonymous'))

    try:
        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            logger.warning("batch_no_files", request_id=request_id)
            return jsonify({'error': '没有上传文件'}), 400

        if len(files) > 50:
            return jsonify({'error': '单次批量处理最多支持 50 张图片'}), 400

        # 解析通用参数（同单图处理）
        quality = max(10, min(100, int(request.form.get('quality', 80))))
        max_width = request.form.get('max_width', type=int)
        max_height = request.form.get('max_height', type=int)
        output_format = request.form.get('format', 'JPEG').upper()
        watermark_text = request.form.get('watermark_text', '')[:200]
        wm_position = request.form.get('wm_position', 'bottom-right')
        wm_opacity = max(0.0, min(1.0, float(request.form.get('wm_opacity', 0.5))))
        wm_font_size = max(12, min(200, int(request.form.get('wm_font_size', 36))))
        wm_color = request.form.get('wm_color', 'white')
        wm_scale = max(0.05, min(0.5, float(request.form.get('wm_scale', 0.2))))

        # 处理公共水印图片（如果有）
        wm_image_file = request.files.get('watermark_image')
        wm_img = None
        wm_scale = max(0.05, min(0.5, float(request.form.get('wm_scale', 0.2))))
        if wm_image_file and wm_image_file.filename != '' and allowed_file(wm_image_file.filename):
            if validate_mime_type(wm_image_file.stream):
                wm_img = Image.open(wm_image_file.stream)
            else:
                logger.warning("batch_watermark_invalid_mime", request_id=request_id)

        results = []
        success_count = 0
        failed_count = 0

        for i, file in enumerate(files):
            if file.filename == '' or not allowed_file(file.filename):
                results.append({'filename': file.filename, 'success': False, 'error': '不支持的文件格式'})
                failed_count += 1
                continue

            if not validate_mime_type(file.stream):
                results.append({'filename': file.filename, 'success': False, 'error': '文件内容不合法'})
                failed_count += 1
                continue

            try:
                file.stream.seek(0)
                img = Image.open(file.stream)
                img = ImageOps.exif_transpose(img)

                # 文字水印
                if request.form.get('watermark_text', ''):
                    img = add_text_watermark(img, request.form.get('watermark_text', ''),
                                            request.form.get('wm_position', 'bottom-right'),
                                            float(request.form.get('wm_opacity', 0.5)),
                                            int(request.form.get('wm_font_size', 36)),
                                            request.form.get('wm_color', 'white'))

                # 图片水印
                if wm_img:
                    img = add_image_watermark(img, wm_img,
                                            request.form.get('wm_position', 'bottom-right'),
                                            float(request.form.get('wm_opacity', 0.5)),
                                            wm_scale)

                # 压缩输出
                quality = max(10, min(100, int(request.form.get('quality', 80))))
                max_width = request.form.get('max_width', type=int)
                max_height = request.form.get('max_height', type=int)
                output_format = request.form.get('format', 'JPEG').upper()

                output = compress_image(img, quality, max_width, max_height, output_format)
                compressed_size = output.getbuffer().nbytes

                ext = 'jpg' if output_format == 'JPEG' else output_format.lower()
                filename = f"watermarked_{uuid.uuid4().hex[:8]}.{ext}"
                output_path = Path(app.config['OUTPUT_FOLDER']) / filename

                with open(output_path, 'wb') as f:
                    f.write(output.getvalue())

                results.append({
                    'filename': filename,
                    'download_url': url_for('download_file', filename=filename),
                    'original_name': file.filename,
                    'success': True
                })
                success_count += 1

            except Exception as e:
                logger.error("batch_item_error", request_id=request_id, filename=file.filename, error=str(e))
                results.append({'filename': file.filename, 'success': False, 'error': str(e)})
                failed_count += 1

        logger.info("batch_complete", request_id=request_id, success=success_count, failed=failed_count)

        return jsonify({
            'success': True,
            'total': len(files),
            'success_count': success_count,
            'failed_count': failed_count,
            'results': results
        })

    except Exception as e:
        logger.error("batch_error", request_id=request_id, error=str(e), exc_info=True)
        return jsonify({'error': '批量处理失败，请稍后重试'}), 500


@app.route('/batch/zip', methods=['POST'])
@require_auth
@limiter.limit('5 per minute')
def batch_zip():
    """批量处理并返回 ZIP 压缩包"""
    request_id = uuid.uuid4().hex[:8]
    logger.info("batch_zip_start", request_id=request_id, user=getattr(g, 'current_user', 'anonymous'))

    try:
        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            return jsonify({'error': '没有上传文件'}), 400

        if len(files) > 50:
            return jsonify({'error': '单次批量处理最多支持 50 张图片'}), 400

        # 解析参数（同 batch_process）
        quality = max(10, min(100, int(request.form.get('quality', 80))))
        max_width = request.form.get('max_width', type=int)
        max_height = request.form.get('max_height', type=int)
        output_format = request.form.get('format', 'JPEG').upper()
        watermark_text = request.form.get('watermark_text', '')[:200]
        wm_position = request.form.get('wm_position', 'bottom-right')
        wm_opacity = max(0.0, min(1.0, float(request.form.get('wm_opacity', 0.5))))
        wm_font_size = max(12, min(200, int(request.form.get('wm_font_size', 36))))
        wm_color = request.form.get('wm_color', 'white')
        wm_scale = max(0.05, min(0.5, float(request.form.get('wm_scale', 0.2))))

        wm_img = None
        wm_image_file = request.files.get('watermark_image')
        if wm_image_file and wm_image_file.filename != '' and allowed_file(wm_image_file.filename):
            if validate_mime_type(wm_image_file.stream):
                wm_img = Image.open(wm_image_file.stream)

        # 内存中创建 ZIP
        zip_buffer = io.BytesIO()
        success_count = 0

        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file in files:
                if file.filename == '' or not allowed_file(file.filename):
                    continue
                if not validate_mime_type(file.stream):
                    continue

                try:
                    file.stream.seek(0)
                    img = Image.open(file.stream)
                    img = ImageOps.exif_transpose(img)

                    if request.form.get('watermark_text', ''):
                        img = add_text_watermark(img, request.form.get('watermark_text', ''),
                                                request.form.get('wm_position', 'bottom-right'),
                                                float(request.form.get('wm_opacity', 0.5)),
                                                int(request.form.get('wm_font_size', 36)),
                                                request.form.get('wm_color', 'white'))

                    if wm_img:
                        img = add_image_watermark(img, wm_img,
                                                request.form.get('wm_position', 'bottom-right'),
                                                float(request.form.get('wm_opacity', 0.5)),
                                                wm_scale)

                    output = compress_image(img, quality,
                                          request.form.get('max_width', type=int),
                                          request.form.get('max_height', type=int),
                                          output_format)

                    ext = 'jpg' if output_format == 'JPEG' else output_format.lower()
                    base_name = Path(file.filename).stem
                    filename = f"watermarked_{base_name}.{ext}"
                    zipf.writestr(filename, output.getvalue())
                    success_count += 1

                except Exception as e:
                    logger.warning("batch_zip_item_error", filename=file.filename, error=str(e))
                    continue

        if success_count == 0:
            return jsonify({'error': '没有成功处理的文件'}), 400

        zip_buffer.seek(0)
        zip_filename = f"watermark_batch_{uuid.uuid4().hex[:8]}.zip"

        logger.info("batch_zip_complete", request_id=request_id, count=success_count)

        return send_file(
            zip_buffer,
            mimetype='application/zip',
            as_attachment=True,
            download_name=zip_filename
        )

    except Exception as e:
        logger.error("batch_zip_error", request_id=request_id, error=str(e), exc_info=True)
        return jsonify({'error': '批量打包失败，请稍后重试'}), 500


@app.route('/download/<filename>')
@require_auth
def download_file(filename):
    """下载处理后的图片"""
    # 防止路径遍历
    filename = secure_filename(filename)
    file_path = Path(app.config['OUTPUT_FOLDER']) / filename
    if not file_path.exists() or not file_path.is_file():
        logger.warning("download_not_found", filename=filename, user=getattr(g, 'current_user', 'anonymous'))
        return jsonify({'error': '文件不存在'}), 404
    logger.info("download_success", filename=filename, user=getattr(g, 'current_user', 'anonymous'))
    return send_file(file_path, as_attachment=True)


# ========== 启动定期清理 ==========
def start_cleanup_scheduler():
    """后台定期清理任务"""
    import threading

    def cleanup_loop():
        while True:
            time.sleep(app.config['CLEANUP_INTERVAL_SECONDS'])
            try:
                cleanup_old_files()
            except Exception as e:
                logger.error("cleanup_scheduler_error", error=str(e))

    thread = threading.Thread(target=cleanup_loop, daemon=True)
    thread.start()
    logger.info("cleanup_scheduler_started", interval=app.config['CLEANUP_INTERVAL_SECONDS'])


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    start_cleanup_scheduler()
    app.run(host='0.0.0.0', port=port, debug=False)