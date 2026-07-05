"""
=============================================================================
模块：问答社区（qa）- 路由定义
=============================================================================
负责人：角色4
涉及数据表：questions, answers

API 路由列表：
  POST /api/qa/question              → 发布提问
  GET  /api/qa/list                  → 问答广场列表
  GET  /api/qa/detail/<int:id>       → 问题详情页
  POST /api/qa/<int:id>/answer       → 用户回复
  PUT  /api/qa/answer/<int:id>/best  → 标记最佳答案
=============================================================================
"""

from flask import request, render_template
from app.modules.qa import qa_bp
from app.models.db import get_db
from utils.response import success, error
from utils.auth import login_required, role_required, get_current_user


# =============================================================================
# TODO: 请在此处实现以下路由函数
# =============================================================================
# 1. 发布提问 POST /api/qa/question
#    - 使用 @login_required 装饰器
#    - 接收参数：title, content, category_id (可选)
#    - INSERT INTO questions
#
# 2. 问答列表 GET /api/qa/list
#    - 接收参数：category_id, sort_by (time/hot), page, page_size
#    - is_top=1 的记录优先显示（置顶标识）
#    - sort_by=time → ORDER BY created_at DESC
#    - sort_by=hot → ORDER BY view_count DESC
#    - status='normal' 筛选
#    - 返回分页数据
#
# 3. 问题详情 GET /api/qa/detail/<int:id>
#    - 查询问题详情
#    - 自动增加 view_count
#    - 查询该问题的所有回复列表（answers JOIN users 获取回复人信息）
#    - is_best=1 的答案标记为最佳
#
# 4. 用户回复 POST /api/qa/<int:id>/answer
#    - 使用 @login_required 装饰器
#    - 接收参数：content
#    - INSERT INTO answers
#    - 同时更新 questions.answer_count + 1
#
# 5. 标记最佳答案 PUT /api/qa/answer/<int:id>/best
#    - 使用 @login_required 装饰器
#    - 仅教练(role='coach')或管理员(role='admin')可操作
#    - UPDATE answers SET is_best = 1
#    - 同一问题的其他答案自动 is_best = 0（一个问题只有一个最佳答案）
# =============================================================================


# ------ 示例路由 ------
@qa_bp.route("/status", methods=["GET"])
def status():
    """模块状态检查"""
    return success(data={
        "module": "问答社区",
        "status": "待开发",
        "developer": "角色4",
        "tables": ["questions", "answers"],
    })


# ------ 页面路由 ------
@qa_bp.route("/list", methods=["GET"])
def list_page():
    """问答广场页面"""
    return render_template("qa_list.html")


@qa_bp.route("/detail/<int:question_id>", methods=["GET"])
def detail_page(question_id):
    """问答详情页面"""
    return render_template("qa_detail.html", question_id=question_id)
