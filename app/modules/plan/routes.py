"""
=============================================================================
模块：健身计划与智能推荐（plan）- 路由定义
=============================================================================
负责人：角色9（拓展功能 - 蔡昊辰）
涉及数据表：plans, users, categories, contents
=============================================================================
"""

from flask import request, render_template

from app.modules.plan import plan_bp
from app.models.db import get_db
from utils.response import success, error
from utils.auth import login_required, get_current_user


# 健身目标 → 分类名称映射
GOAL_CATEGORY_MAP = {
    "增肌": "力量训练",
    "增肌增重": "力量训练",
    "增肌塑形": "力量训练",
    "力量训练": "力量训练",
    "减脂": "有氧运动",
    "减脂塑形": "有氧运动",
    "瑜伽": "瑜伽普拉提",
    "瑜伽健身": "瑜伽普拉提",
    "康复": "康复训练",
    "康复训练": "康复训练",
    "综合体能": "有氧运动",
    "保持健康": "有氧运动",
}


def _match_category_name(fitness_goal):
    """根据用户健身目标匹配分类名称"""
    if not fitness_goal:
        return None

    goal = fitness_goal.strip()
    if goal in GOAL_CATEGORY_MAP:
        return GOAL_CATEGORY_MAP[goal]

    for keyword, category_name in GOAL_CATEGORY_MAP.items():
        if keyword in goal:
            return category_name

    return None


def _get_user_plan(db, plan_id, user_id):
    """查询属于当前用户的计划"""
    return db.query_one(
        "SELECT * FROM plans WHERE id = %s AND user_id = %s",
        (plan_id, user_id),
    )


@plan_bp.route("/recommend", methods=["GET"])
@login_required
def recommend():
    """
    智能推荐教学内容

    1. 读取当前登录用户的 fitness_goal
    2. 根据偏好匹配 categories 表
    3. 从 contents 表推荐该分类下的热门内容（按收藏数/点赞数排序）
    """
    user = get_current_user()
    db = get_db()

    user_info = db.query_one(
        "SELECT fitness_goal FROM users WHERE id = %s",
        (user["id"],),
    )
    fitness_goal = user_info.get("fitness_goal") if user_info else None
    category_name = _match_category_name(fitness_goal)

    params = []
    if category_name:
        sql = """
            SELECT c.id, c.title, c.content_type, c.cover_image, c.description,
                   c.view_count, c.favorite_count, c.like_count,
                   cat.name AS category_name
            FROM contents c
            JOIN categories cat ON c.category_id = cat.id
            WHERE c.status = 'published' AND cat.name = %s
            ORDER BY c.favorite_count DESC, c.like_count DESC, c.view_count DESC
            LIMIT 10
        """
        params = [category_name]
    else:
        sql = """
            SELECT c.id, c.title, c.content_type, c.cover_image, c.description,
                   c.view_count, c.favorite_count, c.like_count,
                   cat.name AS category_name
            FROM contents c
            JOIN categories cat ON c.category_id = cat.id
            WHERE c.status = 'published'
            ORDER BY c.favorite_count DESC, c.like_count DESC, c.view_count DESC
            LIMIT 10
        """

    items = db.query(sql, tuple(params))
    return success(data={
        "fitness_goal": fitness_goal,
        "matched_category": category_name,
        "items": items,
    }, msg="推荐成功")


@plan_bp.route("/list", methods=["GET"])
@login_required
def list_plans():
    """获取当前用户的所有健身计划"""
    user = get_current_user()
    db = get_db()
    plans = db.query(
        """
        SELECT id, user_id, plan_name, exercise_type, target_days,
               duration, note, created_at, updated_at
        FROM plans
        WHERE user_id = %s
        ORDER BY created_at DESC
        """,
        (user["id"],),
    )
    return success(data=plans, msg="查询成功")


@plan_bp.route("/create", methods=["POST"])
@login_required
def create_plan():
    """创建新健身计划"""
    data = request.get_json() or {}
    plan_name = (data.get("plan_name") or "").strip()

    if not plan_name:
        return error(msg="计划名称不能为空", code=400)

    user = get_current_user()
    db = get_db()

    plan_id = db.insert(
        """
        INSERT INTO plans (user_id, plan_name, exercise_type, target_days, duration, note)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            user["id"],
            plan_name,
            data.get("exercise_type"),
            data.get("target_days"),
            data.get("duration"),
            data.get("note"),
        ),
    )
    db.commit()
    return success(data={"id": plan_id}, msg="创建成功")


@plan_bp.route("/<int:plan_id>", methods=["PUT"])
@login_required
def update_plan(plan_id):
    """修改健身计划"""
    data = request.get_json() or {}
    user = get_current_user()
    db = get_db()

    plan = _get_user_plan(db, plan_id, user["id"])
    if not plan:
        return error(msg="计划不存在或无权限", code=404)

    plan_name = data.get("plan_name", plan["plan_name"])
    if not str(plan_name).strip():
        return error(msg="计划名称不能为空", code=400)

    db.execute(
        """
        UPDATE plans
        SET plan_name = %s, exercise_type = %s, target_days = %s,
            duration = %s, note = %s
        WHERE id = %s AND user_id = %s
        """,
        (
            plan_name,
            data.get("exercise_type", plan["exercise_type"]),
            data.get("target_days", plan["target_days"]),
            data.get("duration", plan["duration"]),
            data.get("note", plan["note"]),
            plan_id,
            user["id"],
        ),
    )
    db.commit()
    return success(msg="修改成功")


@plan_bp.route("/<int:plan_id>", methods=["DELETE"])
@login_required
def delete_plan(plan_id):
    """删除健身计划"""
    user = get_current_user()
    db = get_db()

    plan = _get_user_plan(db, plan_id, user["id"])
    if not plan:
        return error(msg="计划不存在或无权限", code=404)

    db.execute(
        "DELETE FROM plans WHERE id = %s AND user_id = %s",
        (plan_id, user["id"]),
    )
    db.commit()
    return success(msg="删除成功")


@plan_bp.route("/remind", methods=["POST"])
@login_required
def set_remind():
    """
    设置计划提醒时间

    验证计划归属后返回提醒信息，前端 remind.js 存入 localStorage 并触发定时提醒。
    """
    data = request.get_json() or {}
    plan_id = data.get("plan_id")
    remind_time = (data.get("remind_time") or "").strip()

    if not plan_id:
        return error(msg="请指定计划ID", code=400)
    if not remind_time:
        return error(msg="请设置提醒时间", code=400)

    parts = remind_time.split(":")
    if len(parts) != 2 or not all(part.isdigit() for part in parts):
        return error(msg="提醒时间格式应为 HH:MM", code=400)

    hours, minutes = int(parts[0]), int(parts[1])
    if hours > 23 or minutes > 59:
        return error(msg="提醒时间无效", code=400)

    user = get_current_user()
    db = get_db()
    plan = _get_user_plan(db, plan_id, user["id"])
    if not plan:
        return error(msg="计划不存在或无权限", code=404)

    return success(data={
        "plan_id": plan_id,
        "plan_name": plan["plan_name"],
        "remind_time": remind_time,
    }, msg="提醒设置成功")


# =============================================================================
# 页面路由
# =============================================================================
@plan_bp.route("/plans", methods=["GET"])
def plan_list_page():
    """我的健身计划列表页面"""
    return render_template("plan_list.html")


@plan_bp.route("/edit", methods=["GET"])
@plan_bp.route("/edit/<int:plan_id>", methods=["GET"])
def plan_edit_page(plan_id=None):
    """创建/编辑健身计划页面"""
    return render_template("plan_edit.html", plan_id=plan_id)


@plan_bp.route("/recommend-page", methods=["GET"])
def recommend_page():
    """智能推荐页面"""
    return render_template("recommend.html")
