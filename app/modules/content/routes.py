"""
=============================================================================
模块：教学内容（content）- 路由定义
=============================================================================
负责人：角色3
涉及数据表：categories, contents, favorites, likes

API 路由列表：
  GET  /api/content/categories          → 健身分类导航列表
  GET  /api/content/list                → 教学内容分页列表
  GET  /api/content/detail/<int:id>     → 教学内容详情页
  GET  /api/content/search              → 标题模糊搜索
  POST /api/content/<int:id>/favorite   → 收藏/取消收藏
  POST /api/content/<int:id>/like       → 点赞/取消点赞
  GET  /api/content/my-favorites        → 我的收藏列表
=============================================================================
"""

from flask import request, render_template
from app.modules.content import content_bp
from app.models.db import get_db
from utils.response import success, error
from utils.auth import login_required, get_current_user


# =============================================================================
# TODO: 请在此处实现以下路由函数
# =============================================================================
# 1. 分类导航 GET /api/content/categories
#    - 查询所有 status='active' 的分类，按 sort_order DESC 排序
#
# 2. 内容列表 GET /api/content/list
#    - 接收参数：category_id, content_type, status='published', page, page_size
#    - 支持多条件组合筛选
#    - 返回分页数据（使用 response.paginate()）
#    - LEFT JOIN categories 获取分类名称
#
# 3. 内容详情 GET /api/content/detail/<int:id>
#    - 查询单条内容详情
#    - 自动增加 view_count（UPDATE contents SET view_count = view_count + 1）
#    - 查询当前用户是否已收藏/已点赞（用于前端按钮状态）
#
# 4. 模糊搜索 GET /api/content/search
#    - 接收参数：keyword, page, page_size
#    - 使用 FULLTEXT 全文索引搜索（MATCH(title) AGAINST(%s IN BOOLEAN MODE)）
#    - 或使用 LIKE %keyword% 模糊搜索
#
# 5. 收藏切换 POST /api/content/<int:id>/favorite
#    - 使用 @login_required 装饰器
#    - 检查是否已收藏：已收藏→DELETE，未收藏→INSERT
#    - 触发器自动更新 contents.favorite_count
#
# 6. 点赞切换 POST /api/content/<int:id>/like
#    - 使用 @login_required 装饰器
#    - 检查是否已点赞：已点赞→DELETE，未点赞→INSERT
#    - 触发器自动更新 contents.like_count
#
# 7. 我的收藏 GET /api/content/my-favorites
#    - 使用 @login_required 装饰器
#    - JOIN favorites + contents 查询当前用户的收藏列表
# =============================================================================


# ------ 示例路由 ------
@content_bp.route("/status", methods=["GET"])
def status():
    """模块状态检查"""
    return success(data={
        "module": "教学内容",
        "status": "待开发",
        "developer": "角色3",
        "tables": ["categories", "contents", "favorites", "likes"],
    })


# ------ 页面路由 ------
@content_bp.route("/list", methods=["GET"])
def list_page():
    """教学内容列表页面"""
    return render_template("content_list.html")


@content_bp.route("/detail/<int:content_id>", methods=["GET"])
def detail_page(content_id):
    """教学内容详情页面"""
    return render_template("content_detail.html", content_id=content_id)
