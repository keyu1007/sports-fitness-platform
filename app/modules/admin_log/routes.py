"""
=============================================================================
模块：后台-留言与日志查询（admin_log）- 路由定义
=============================================================================
负责人：角色7
涉及数据表：messages, logs

API 路由列表：
  POST /api/admin/log/messages         → 前台用户发表留言
  GET  /api/admin/log/messages         → 后台留言列表查询
  GET  /api/admin/log/logs             → 操作日志查询（按时间/操作人/操作类型筛选）
=============================================================================
"""

from flask import request, render_template
from app.modules.admin_log import admin_log_bp
from app.models.db import get_db
from utils.response import success, error
from utils.auth import login_required, role_required, get_current_user


# =============================================================================
# TODO: 请在此处实现以下路由函数
# =============================================================================
# 1. 用户发表留言 POST /api/admin/log/messages
#    - 使用 @login_required 装饰器
#    - 接收参数：content
#    - INSERT INTO messages (status 默认为 'pending')
#
# 2. 留言列表查询 GET /api/admin/log/messages
#    - 使用 @role_required(['admin']) 装饰器
#    - 支持按 status 筛选（pending/approved/rejected）
#    - 支持按时间范围筛选（start_date, end_date）
#    - JOIN users 获取留言人用户名
#    - 支持分页
#
# 3. 操作日志查询 GET /api/admin/log/logs
#    - 使用 @role_required(['admin']) 装饰器
#    - 支持按操作人（user_id）筛选
#    - 支持按操作类型（action）筛选
#    - 支持按时间范围（start_date, end_date）筛选
#    - 支持按目标类型（target_type）筛选
#    - JOIN users 获取操作人用户名
#    - 按 created_at DESC 排序
#    - 支持分页
# =============================================================================


# ------ 示例路由 ------
@admin_log_bp.route("/status", methods=["GET"])
def status():
    """模块状态检查"""
    return success(data={
        "module": "后台-留言与日志查询",
        "status": "待开发",
        "developer": "角色7",
        "tables": ["messages", "logs"],
    })


# ------ 页面路由 ------
@admin_log_bp.route("/messages", methods=["GET"])
def messages_page():
    """留言管理页面"""
    return render_template("admin_log_messages.html")


@admin_log_bp.route("/logs", methods=["GET"])
def logs_page():
    """操作日志查询页面"""
    return render_template("admin_log_logs.html")
