"""
=============================================================================
体育健身指导平台 - Flask 应用初始化
=============================================================================
使用工厂模式 create_app() 创建 Flask 实例，便于：
  1. 多环境切换（开发 / 测试 / 生产）
  2. 按需注册蓝图
  3. 统一配置管理
=============================================================================
"""

import os
from flask import Flask

# 导入配置
from config import config_map


def create_app(config_name=None):
    """
    Flask 应用工厂函数

    参数:
        config_name (str): 配置名称，可选值：'development' | 'production' | 'testing'
                           默认从环境变量 FLASK_ENV 读取，若未设置则使用 'default'

    返回:
        Flask: 配置完成的 Flask 应用实例
    """
    # --- 确定使用的配置 ---
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "default")

    # --- 创建 Flask 实例 ---
    app = Flask(
        __name__,
        template_folder="templates",       # 公共模板目录
        static_folder="static",            # 公共静态文件目录
        static_url_path="/static",         # 静态文件 URL 前缀
    )

    # --- 加载配置 ---
    app.config.from_object(config_map.get(config_name, config_map["default"]))

    # --- 确保上传目录存在 ---
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # --- 注册请求拆卸钩子（自动归还数据库连接）---
    from app.models.db import close_db
    app.teardown_appcontext(close_db)

    # --- 注册全局错误处理 ---
    register_error_handlers(app)

    # --- 注册所有蓝图模块 ---
    register_blueprints(app)

    # --- 注册全局上下文（模板中可直接使用的变量）---
    @app.context_processor
    def inject_global_vars():
        """
        向所有模板注入全局变量
        用法：在模板中直接使用 {{ app_name }}、{{ app_version }}
        """
        return {
            "app_name": "体育健身指导平台",
            "app_version": "1.0.0",
        }

    # --- 首页路由 ---
    @app.route("/")
    def index():
        """平台首页"""
        return """
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <title>体育健身指导平台</title>
            <style>
                body { font-family: 'Microsoft YaHei', sans-serif;
                       text-align: center; padding-top: 100px;
                       background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                       color: #fff; min-height: 100vh; margin: 0; }
                h1 { font-size: 48px; margin-bottom: 10px; }
                p { font-size: 20px; opacity: 0.9; }
                .subtitle { font-size: 16px; opacity: 0.7; margin-top: 30px; }
            </style>
        </head>
        <body>
            <h1>🏋️ 体育健身指导平台</h1>
            <p>Sports Fitness Guidance Platform</p>
            <p class="subtitle">Flask + MySQL 全栈项目 | 8人协作开发<br>项目框架已就绪 ✓</p>
        </body>
        </html>
        """

    return app


# =============================================================================
# 蓝图注册
# =============================================================================
def register_blueprints(flask_app):
    """
    注册所有业务模块蓝图

    每个蓝图代表一个独立的业务模块，由对应开发人员负责实现。
    蓝图 URL 前缀严格按下表约定：

    | 模块        | 蓝图名称            | URL 前缀              | 负责人   |
    |------------|--------------------|----------------------|---------|
    | 个人中心     | auth_bp            | /api/auth            | 角色2   |
    | 教学内容     | content_bp         | /api/content         | 角色3   |
    | 问答社区     | qa_bp              | /api/qa              | 角色4   |
    | 后台内容管理  | admin_content_bp   | /api/admin/content   | 角色5   |
    | 系统监管     | admin_system_bp    | /api/admin/system    | 角色6   |
    | 留言与日志   | admin_log_bp       | /api/admin/log       | 角色7   |
    | 统计看板     | stats_bp           | /api/stats           | 角色1   |

    注意：参数名使用 flask_app 而非 app，避免与 Python 包名 app 冲突
          （import app.modules.xxx.routes 会将 app 绑定为模块对象）
    """

    # --- 前台模块 ---
    from app.modules.auth import auth_bp
    import app.modules.auth.routes       # 触发 @bp.route 装饰器注册
    flask_app.register_blueprint(auth_bp, url_prefix="/api/auth")

    from app.modules.content import content_bp
    import app.modules.content.routes
    flask_app.register_blueprint(content_bp, url_prefix="/api/content")

    from app.modules.qa import qa_bp
    import app.modules.qa.routes
    flask_app.register_blueprint(qa_bp, url_prefix="/api/qa")

    # --- 后台模块 ---
    from app.modules.admin_content import admin_content_bp
    import app.modules.admin_content.routes
    flask_app.register_blueprint(admin_content_bp, url_prefix="/api/admin/content")

    from app.modules.admin_system import admin_system_bp
    import app.modules.admin_system.routes
    flask_app.register_blueprint(admin_system_bp, url_prefix="/api/admin/system")

    from app.modules.admin_log import admin_log_bp
    import app.modules.admin_log.routes
    flask_app.register_blueprint(admin_log_bp, url_prefix="/api/admin/log")

    # --- 统计看板 ---
    from app.modules.stats import stats_bp
    import app.modules.stats.routes
    flask_app.register_blueprint(stats_bp, url_prefix="/api/stats")

    # --- 拓展功能：健身计划与智能推荐（角色9） ---
    from app.modules.plan import plan_bp
    import app.modules.plan.routes
    flask_app.register_blueprint(plan_bp, url_prefix="/api/plan")


# =============================================================================
# 全局错误处理
# =============================================================================
def register_error_handlers(app):
    """
    注册全局 HTTP 错误处理器
    统一返回 JSON 格式错误信息（API 风格），也可根据需要返回 HTML 错误页面
    """

    from flask import request, jsonify

    @app.errorhandler(400)
    def bad_request(error):
        """400 - 请求参数错误"""
        return jsonify({"code": 400, "data": None, "msg": "请求参数错误"}), 400

    @app.errorhandler(401)
    def unauthorized(error):
        """401 - 未登录"""
        return jsonify({"code": 401, "data": None, "msg": "请先登录"}), 401

    @app.errorhandler(403)
    def forbidden(error):
        """403 - 无权限"""
        return jsonify({"code": 403, "data": None, "msg": "无操作权限"}), 403

    @app.errorhandler(404)
    def not_found(error):
        """404 - 资源不存在"""
        return jsonify({"code": 404, "data": None, "msg": "资源不存在"}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        """405 - 请求方法不允许"""
        return jsonify({"code": 405, "data": None, "msg": "请求方法不允许"}), 405

    @app.errorhandler(413)
    def request_entity_too_large(error):
        """413 - 上传文件过大"""
        return jsonify({"code": 413, "data": None, "msg": "上传文件大小超出限制"}), 413

    @app.errorhandler(500)
    def internal_server_error(error):
        """500 - 服务器内部错误"""
        app.logger.error(f"服务器内部错误: {error}")
        return jsonify({"code": 500, "data": None, "msg": "服务器内部错误"}), 500
