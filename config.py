"""
=============================================================================
体育健身指导平台 - 全局配置文件
=============================================================================
包含：数据库连接、SECRET_KEY、上传路径、分页配置等所有配置项
=============================================================================
"""

import os

# ---------------------------------------------------------------
# 项目根目录
# ---------------------------------------------------------------
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


# ---------------------------------------------------------------
# Flask 基础配置
# ---------------------------------------------------------------
class Config:
    """基础配置类（所有环境共用）"""

    # --- Flask SECRET_KEY（用于 session 加密，生产环境务必修改）---
    SECRET_KEY = os.environ.get("SECRET_KEY") or "sports-fitness-platform-secret-key-2025"

    # --- 调试模式（生产环境请设为 False）---
    DEBUG = True

    # --- JSON 中文不乱码 ---
    JSON_AS_ASCII = False

    # --- Session 配置 ---
    # session 有效期（秒），默认 7 天
    PERMANENT_SESSION_LIFETIME = 7 * 24 * 60 * 60


    # ---------------------------------------------------------------
    # MySQL 数据库配置
    # ---------------------------------------------------------------
    # 默认数据库连接参数（已修改为咱们本地创建的账号）
    DB_HOST = os.environ.get("DB_HOST") or "127.0.0.1"
    DB_PORT = int(os.environ.get("DB_PORT", 3306))
    DB_USER = os.environ.get("DB_USER") or "fitness_app"
    DB_PASSWORD = os.environ.get("DB_PASSWORD") or "App@123456"
    DB_NAME = os.environ.get("DB_NAME") or "sports_fitness_db"
    DB_CHARSET = "utf8mb4"

    # --- 连接池参数 ---
    DB_POOL_MIN_CACHED = 2       # 连接池最小空闲连接数
    DB_POOL_MAX_CACHED = 10      # 连接池最大空闲连接数
    DB_POOL_MAX_CONNECTIONS = 20 # 连接池最大连接数
    DB_POOL_BLOCKING = True      # 连接池满时是否阻塞等待
    DB_POOL_PING = 1             # ping MySQL 服务端检查连接是否存活（0=不ping）


    # ---------------------------------------------------------------
    # 文件上传配置
    # ---------------------------------------------------------------
    # 上传文件存储目录（相对于项目根目录）
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "uploads")

    # 允许上传的文件扩展名（白名单）
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "bmp", "webp"}
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "avi", "mov", "wmv", "flv"}
    ALLOWED_DOC_EXTENSIONS = {"pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx"}

    # 合并所有允许的扩展名
    ALLOWED_EXTENSIONS = ALLOWED_IMAGE_EXTENSIONS | ALLOWED_VIDEO_EXTENSIONS | ALLOWED_DOC_EXTENSIONS

    # 最大上传文件大小（单位：字节），默认 50MB
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_UPLOAD_SIZE", 50 * 1024 * 1024))

    # 文件访问基础 URL
    UPLOAD_URL_PREFIX = "/static/uploads/"


    # ---------------------------------------------------------------
    # 分页配置
    # ---------------------------------------------------------------
    PAGE_SIZE = 10           # 每页默认条数
    PAGE_SIZE_MAX = 100      # 每页最大条数（防止恶意请求）


    # ---------------------------------------------------------------
    # 日志配置
    # ---------------------------------------------------------------
    LOG_LEVEL = os.environ.get("LOG_LEVEL") or "INFO"


# ---------------------------------------------------------------
# 不同环境配置（可扩展）
# ---------------------------------------------------------------
class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False


class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    DB_NAME = "sports_fitness_test"


# ---------------------------------------------------------------
# 配置字典（供 create_app 选择）
# ---------------------------------------------------------------
config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}