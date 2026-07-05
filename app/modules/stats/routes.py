"""
=============================================================================
模块：统计看板（stats）- 路由定义
=============================================================================
负责人：角色1（组长/架构师）
涉及数据表：全部10张表（只读统计查询）

API 路由列表：
  GET /api/stats/overview      → 全站概览数据
  GET /api/stats/content       → 内容统计
  GET /api/stats/user          → 用户统计
  GET /api/stats/checkin       → 打卡统计

后台首页：
  GET /api/stats/dashboard     → 管理后台统计看板页面（含数据图表）
=============================================================================
"""

from flask import request, render_template
from app.modules.stats import stats_bp
from app.models.db import get_db
from utils.response import success, error
from utils.auth import login_required, role_required


# =============================================================================
# TODO: 请在此处实现以下路由函数
# =============================================================================
# 1. 全站概览 GET /api/stats/overview
#    - 使用 @role_required(['admin']) 装饰器
#    - 统计：
#      * 用户总数 / 本月新增 / 今日活跃
#      * 内容总数 / 已发布数 / 草稿数
#      * 问答总数 / 待回复数
#      * 今日打卡人数
#      * 留言待审核数
#    - 返回概览数据卡片
#
# 2. 内容统计 GET /api/stats/content
#    - 使用 @role_required(['admin']) 装饰器
#    - 各分类内容数量分布（GROUP BY category_id）
#    - 热门内容 Top10（按 view_count DESC）
#    - 内容类型分布（article/video/image 各占比例）
#
# 3. 用户统计 GET /api/stats/user
#    - 使用 @role_required(['admin']) 装饰器
#    - 近30天注册趋势（按日期 GROUP BY）
#    - 健身目标分布（按 fitness_goal GROUP BY）
#    - 活跃打卡排行 Top10（按打卡次数）
#
# 4. 打卡统计 GET /api/stats/checkin
#    - 使用 @role_required(['admin']) 装饰器
#    - 近30天每日打卡人次趋势
#    - 运动类型分布
#    - 平均运动时长/卡路里
#
# 5. 后台首页 GET /api/stats/dashboard
#    - HTML 页面，使用 ECharts/Chart.js 渲染统计图表
#    - 包含：概览数字卡片 + 折线图（注册/打卡趋势）+ 饼图（分类/类型分布）+ 排行榜
# =============================================================================


# ------ 示例路由 ------
@stats_bp.route("/status", methods=["GET"])
def status():
    """模块状态检查"""
    return success(data={
        "module": "统计看板",
        "status": "待开发",
        "developer": "角色1（组长）",
        "tables": ["全部10张表"],
    })


# ------ 页面路由 ------
@stats_bp.route("/dashboard", methods=["GET"])
def dashboard_page():
    """管理后台统计看板首页"""
    return render_template("dashboard.html")
