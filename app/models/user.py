"""
=============================================================================
User 模型 — 兼容 flask_login，底层使用 pymysql 原生 SQL
=============================================================================
为角色2 的 auth 模块提供与 SQLAlchemy 风格兼容的 User 类接口。
"""

from flask_login import UserMixin
from app.models.db import get_db


class Query:
    """模拟 SQLAlchemy query 对象，底层调 get_db()"""

    def __init__(self, model_class):
        self._model = model_class
        self._filters = {}

    def filter_by(self, **kwargs):
        self._filters.update(kwargs)
        return self

    def first(self):
        if not self._filters:
            return None
        clauses = " AND ".join(f"{k}=%s" for k in self._filters)
        sql = f"SELECT * FROM users WHERE {clauses} LIMIT 1"
        db = get_db()
        row = db.query_one(sql, tuple(self._filters.values()))
        # 不手动 close，连接由 Flask teardown 钩子统一管理
        return self._model(**row) if row else None


class User(UserMixin):
    """
    用户模型 — 兼容 flask_login.UserMixin

    使用方式（与 SQLAlchemy 风格兼容）：
        user = User.query.filter_by(username="admin").first()
        new_user = User(username="test", password="...", phone="...")
        new_user.save()
    """

    query = Query(None)  # 类级别，在类定义完成后重新赋值

    def __init__(self, **kwargs):
        self.id = kwargs.get("id")
        self.username = kwargs.get("username", "")
        self.password = kwargs.get("password", "")
        self.phone = kwargs.get("phone", "")
        self.email = kwargs.get("email", "")
        self.real_name = kwargs.get("real_name", "")
        self.gender = kwargs.get("gender", "other")
        self.age = kwargs.get("age")
        self.height = kwargs.get("height")
        self.weight = kwargs.get("weight")
        self.fitness_goal = kwargs.get("fitness_goal", "")
        self.role = kwargs.get("role", "user")
        self.status = kwargs.get("status", "active")
        self.avatar = kwargs.get("avatar")
        self.create_time = kwargs.get("create_time") or kwargs.get("created_at")
        self.created_at = kwargs.get("created_at") or kwargs.get("create_time")
        self.updated_at = kwargs.get("updated_at")

    def save(self):
        """保存新用户到数据库"""
        db = get_db()
        new_id = db.insert(
            """INSERT INTO users (username, password, phone, role, status, created_at)
               VALUES (%s, %s, %s, %s, %s, NOW())""",
            (self.username, self.password, self.phone, self.role, self.status)
        )
        db.commit()
        self.id = new_id
        return self

    def update(self, **kwargs):
        """更新用户字段"""
        sets = ", ".join(f"{k}=%s" for k in kwargs)
        values = list(kwargs.values()) + [self.id]
        db = get_db()
        db.execute(f"UPDATE users SET {sets} WHERE id=%s", tuple(values))
        db.commit()
        db.close()
        for k, v in kwargs.items():
            setattr(self, k, v)

    def get_id(self):
        """flask_login 需要的方法"""
        return str(self.id)


# 修正 Query 的 model 引用
User.query = Query(User)
