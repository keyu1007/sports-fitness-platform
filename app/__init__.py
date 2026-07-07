"""
=============================================================================
体育健身指导平台 - Flask 应用初始化
=============================================================================
"""

import os
from flask import Flask

from config import config_map


# =============================================================================
# 模块级 db 代理（兼容 from app import db）
# 在 create_app() 之前定义，确保 auth 模块导入时不会报错
# =============================================================================
class _SessionProxy:
    """模拟 SQLAlchemy db.session"""
    @staticmethod
    def add(obj):
        if hasattr(obj, "save"):
            obj.save()

    @staticmethod
    def commit():
        pass  # save() 内部已 commit


class _DBProxy:
    session = _SessionProxy()


db = _DBProxy()  # 模块级单例，可直接 from app import db


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "default")

    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
        static_url_path="/static",
    )

    app.config.from_object(config_map.get(config_name, config_map["default"]))

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # --- 数据库连接拆卸钩子 ---
    from app.models.db import close_db
    app.teardown_appcontext(close_db)

    # --- Flask-Login 初始化 ---
    from flask_login import LoginManager
    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.login_message = "请先登录"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        """flask_login 回调：根据用户ID加载 User 对象"""
        from app.models.user import User
        return User.query.filter_by(id=int(user_id)).first()

    # --- 预初始化数据库连接池（避免在请求外调用时 current_app 不可用）---
    with app.app_context():
        from app.models.db import DatabasePool
        DatabasePool.get_pool(app)

    # --- 注册全局错误处理 ---
    register_error_handlers(app)

    # --- 注册所有蓝图 ---
    register_blueprints(app)

    # --- 全局模板变量 ---
    @app.context_processor
    def inject_global_vars():
        return {
            "app_name": "体育健身指导平台",
            "app_version": "1.0.0",
        }

    # --- 首页 ---
    @app.route("/")
    def index():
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
            <h1>Sports Fitness Platform</h1>
            <p>Sports Fitness Guidance Platform</p>
            <p class="subtitle">Flask + MySQL | 8-person team<br>Framework ready</p>
        </body>
        </html>
        """

    return app


def register_blueprints(flask_app):
    # --- auth 模块：使用 init_auth() 方式注册 ---
    from app.modules.auth import init_auth
    init_auth(flask_app)

    # --- 其他模块：标准蓝图注册 ---
    from app.modules.content import content_bp
    import app.modules.content.routes
    flask_app.register_blueprint(content_bp, url_prefix="/api/content")

    from app.modules.qa import qa_bp
    import app.modules.qa.routes
    flask_app.register_blueprint(qa_bp, url_prefix="/api/qa")

    from app.modules.admin_content import admin_content_bp
    import app.modules.admin_content.routes
    flask_app.register_blueprint(admin_content_bp, url_prefix="/api/admin/content")

    from app.modules.admin_system import admin_system_bp
    import app.modules.admin_system.routes
    flask_app.register_blueprint(admin_system_bp, url_prefix="/api/admin/system")

    from app.modules.admin_log import admin_log_bp
    import app.modules.admin_log.routes
    flask_app.register_blueprint(admin_log_bp, url_prefix="/api/admin/log")

    from app.modules.stats import stats_bp
    import app.modules.stats.routes
    flask_app.register_blueprint(stats_bp, url_prefix="/api/stats")


def register_error_handlers(app):
    from flask import jsonify

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"code": 400, "data": None, "msg": "请求参数错误"}), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({"code": 401, "data": None, "msg": "请先登录"}), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({"code": 403, "data": None, "msg": "无操作权限"}), 403

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"code": 404, "data": None, "msg": "资源不存在"}), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        app.logger.error(f"服务器内部错误: {error}")
        return jsonify({"code": 500, "data": None, "msg": "服务器内部错误"}), 500
