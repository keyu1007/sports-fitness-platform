"""
=============================================================================
模块：后台-系统监管（admin_system）- 路由定义
=============================================================================
负责人：角色6
涉及数据表：users, questions, messages

API 路由列表：
  GET    /api/admin/system/users                  → 用户列表
  PUT    /api/admin/system/users/<int:id>/freeze   → 冻结账户
  PUT    /api/admin/system/users/<int:id>/unfreeze → 解冻账户
  PUT    /api/admin/system/users/<int:id>/password → 重置密码
  PUT    /api/admin/system/users/<int:id>/role     → 分配角色
  DELETE /api/admin/system/questions/<int:id>      → 删除违规问答
  PUT    /api/admin/system/questions/<int:id>/top  → 精选问答置顶
  PUT    /api/admin/system/questions/<int:id>/untop→ 取消置顶
  GET    /api/admin/system/messages                → 留言审核列表
  PUT    /api/admin/system/messages/<int:id>/approve  → 通过留言
  PUT    /api/admin/system/messages/<int:id>/reject   → 驳回留言
  PUT    /api/admin/system/messages/<int:id>/reply    → 管理员回复
=============================================================================
"""

from flask import request, render_template
from app.modules.admin_system import admin_system_bp
from app.models.db import get_db
from utils.response import success, error
from utils.auth import login_required, role_required, get_current_user, hash_password
from utils.logger import log_operation


# =============================================================================
# TODO: 请在此处实现以下路由函数
# =============================================================================
# 1. 用户列表 GET /api/admin/system/users
#    - 使用 @role_required(['admin']) 装饰器
#    - 支持按 username, role, status 筛选 + 分页
#    - 不返回密码字段
#
# 2. 冻结/解冻账户 PUT .../users/<int:id>/freeze | /unfreeze
#    - UPDATE users SET status = 'frozen'/'active'
#    - 记录操作日志
#
# 3. 重置密码 PUT .../users/<int:id>/password
#    - 使用 hash_password() 将密码重置为默认密码
#    - 记录操作日志
#
# 4. 分配角色 PUT .../users/<int:id>/role
#    - 修改 users.role 字段
#    - 记录操作日志
#
# 5. 问答管理
#    - 删除问答：UPDATE questions SET status = 'deleted'
#    - 置顶/取消置顶：UPDATE questions SET is_top = 1/0
#    - 记录操作日志
#
# 6. 留言审核
#    - 待审核列表：status='pending'
#    - 通过：status='approved'
#    - 驳回：status='rejected'
#    - 回复：UPDATE reply_content + replied_at
#    - 记录操作日志
# =============================================================================


# ------ 示例路由 ------
@admin_system_bp.route("/status", methods=["GET"])
def status():
    """模块状态检查"""
    return success(data={
        "module": "后台-系统监管",
        "status": "待开发",
        "developer": "角色6",
        "tables": ["users", "questions", "messages"],
    })


# ------ 页面路由 ------
@admin_system_bp.route("/users", methods=["GET"])
def users_page():
    """用户管理页面"""
    return render_template("admin_users.html")


@admin_system_bp.route("/questions", methods=["GET"])
def questions_page():
    """问答审核页面"""
    return render_template("admin_questions.html")


@admin_system_bp.route("/messages", methods=["GET"])
def messages_page():
    """留言审核页面"""
    return render_template("admin_messages.html")
