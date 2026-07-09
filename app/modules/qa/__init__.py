"""
=============================================================================
模块：问答社区（qa）
=============================================================================
负责人：角色4
涉及数据表：questions, answers

功能清单：
  - POST /api/qa/question              → 发布提问
  - GET  /api/qa/list                  → 问答广场列表（置顶优先、分类筛选、排序）
  - GET  /api/qa/detail/<int:id>       → 问题详情页（含回复列表）
  - POST /api/qa/<int:id>/answer       → 用户回复
  - PUT  /api/qa/answer/<int:id>/best  → 标记最佳答案（教练/管理员）
=============================================================================
"""

from flask import Blueprint
qa_bp = Blueprint("qa", __name__, template_folder="templates", url_prefix="/api/qa")
from . import routes