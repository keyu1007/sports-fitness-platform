from flask import Blueprint

# 创建后台内容管理蓝图
admin_content_bp = Blueprint(
    'admin_content_bp',
    __name__,
    template_folder='templates'
)