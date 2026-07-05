"""
=============================================================================
体育健身指导平台 - 统一返回格式工具
=============================================================================
提供 success() 和 error() 两个函数，确保全站 API 返回格式一致。

返回格式规范：
    成功：{"code": 200, "data": {...}, "msg": "操作成功"}
    失败：{"code": 4xx/5xx, "data": null, "msg": "错误描述"}

使用示例：
    from utils.response import success, error

    @auth_bp.route("/login", methods=["POST"])
    def login():
        user = verify_user(username, password)
        if user:
            return success(data={"user_id": user["id"]}, msg="登录成功")
        else:
            return error(msg="用户名或密码错误", code=401)
=============================================================================
"""

from flask import jsonify


def success(data=None, msg="操作成功", code=200):
    """
    统一成功响应

    参数:
        data (any): 返回的数据，可以是 dict、list、None 等
        msg  (str): 提示信息，默认 "操作成功"
        code (int): HTTP 状态码，默认 200

    返回:
        Flask Response: JSON 格式响应

    示例:
        success(data={"id": 1, "name": "张三"})
        success(data=[], msg="查询成功")
        success(msg="删除成功")
    """
    return jsonify({
        "code": code,
        "data": data,
        "msg": msg,
    }), code


def error(msg="操作失败", code=400, data=None):
    """
    统一错误响应

    参数:
        msg  (str): 错误提示信息，默认 "操作失败"
        code (int): HTTP 状态码，默认 400
                    常用：400=参数错误 401=未登录 403=无权限 404=不存在 500=服务器错误
        data (any): 附加数据（如字段验证错误详情），默认 None

    返回:
        Flask Response: JSON 格式响应

    示例:
        error(msg="用户名已存在", code=409)
        error(msg="请先登录", code=401)
        error(msg="参数校验失败", code=400, data={"field": "email", "reason": "格式不正确"})
    """
    return jsonify({
        "code": code,
        "data": data,
        "msg": msg,
    }), code


def paginate(page=1, page_size=10, total=0, items=None):
    """
    统一分页响应格式

    参数:
        page      (int): 当前页码
        page_size (int): 每页条数
        total     (int): 总记录数
        items    (list): 当前页数据列表

    返回:
        dict: 分页数据结构

    示例:
        items = query_content_list(page=1, page_size=10)
        total = count_content_total()
        return success(data=paginate(1, 10, total, items))
    """
    if items is None:
        items = []

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
        "has_prev": page > 1,
        "has_next": page < total_pages,
        "items": items,
    }
