"""
=============================================================================
模块：教学内容（content）
=============================================================================
负责人：角色3
涉及数据表：categories, contents, favorites, likes

功能清单：
  - GET  /api/content/categories          → 健身分类导航列表
  - GET  /api/content/list                → 教学内容分页列表（支持分类/类型筛选）
  - GET  /api/content/detail/<int:id>     → 教学内容详情页
  - GET  /api/content/search              → 标题模糊搜索
  - POST /api/content/<int:id>/favorite   → 收藏/取消收藏
  - POST /api/content/<int:id>/like       → 点赞/取消点赞
  - GET  /api/content/my-favorites        → 我的收藏列表
=============================================================================
"""

from flask import Blueprint

content_bp = Blueprint(
    "content",
    __name__,
    template_folder="templates",
)
