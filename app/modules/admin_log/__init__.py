"""
=============================================================================
模块：后台-留言与日志查询（admin_log）
=============================================================================
负责人：角色7
涉及数据表：messages, logs

功能清单：
  - POST  /api/admin/log/messages              → 前台用户发表留言
  - GET   /api/admin/log/messages              → 后台留言列表查询
  - GET   /api/admin/log/logs                  → 操作日志查询（按时间/操作人/操作类型筛选）
=============================================================================
"""

from flask import Blueprint

admin_log_bp = Blueprint(
    "admin_log",
    __name__,
    template_folder="templates",
)
