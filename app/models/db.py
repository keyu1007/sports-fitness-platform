"""
=============================================================================
体育健身指导平台 - 数据库连接池管理
=============================================================================
基于 PyMySQL + DBUtils.PooledDB 实现连接池，提供 get_db() 便捷函数。

核心类：
  - DatabasePool: 单例连接池管理器
  - Database:     数据库操作封装（参数化查询、事务、自动释放）

使用示例：
    from app.models.db import get_db

    # 查询（自动提交关闭，只需读）
    db = get_db()
    users = db.query("SELECT * FROM users WHERE status = %s", ("active",))
    # db 在请求结束自动归还连接池

    # 增删改（需要显式提交）
    db = get_db()
    db.execute("INSERT INTO checkins (user_id, checkin_date) VALUES (%s, %s)", (1, "2025-01-01"))
    db.commit()   # 必须调用 commit() 才会生效

    # 事务（多条 SQL 原子执行）
    db = get_db()
    try:
        db.execute(sql1, params1)
        db.execute(sql2, params2)
        db.commit()  # 全部成功才提交
    except:
        db.rollback()  # 任一失败则回滚
        raise
=============================================================================
"""

import pymysql
from dbutils.pooled_db import PooledDB
from flask import g, current_app


# =============================================================================
# 数据库封装类
# =============================================================================
class Database:
    """
    数据库操作封装

    封装 pymysql 连接和游标，提供：
      - query(sql, params):   执行查询，返回字典列表
      - execute(sql, params): 执行增删改，返回影响行数
      - commit():             提交事务
      - rollback():           回滚事务
      - close():              归还连接到连接池
      - cursor():             获取原生游标（用于存储过程等高级操作）

    所有 SQL 操作均使用参数化查询（%s 占位符），防止 SQL 注入。
    """

    def __init__(self, conn):
        """
        初始化数据库操作对象

        参数:
          conn: pymysql 连接对象（从连接池获取）
        """
        self._conn = conn
        self._cursor = None

    # ------------------------------------------------------------------
    # 查询操作（自动使用 DictCursor）
    # ------------------------------------------------------------------
    def query(self, sql, params=None):
        """
        执行 SELECT 查询

        参数:
          sql    (str): SQL 查询语句（使用 %s 作为占位符）
          params (tuple/dict): 查询参数

        返回:
          list[dict]: 查询结果列表，每行为一个字典（列名→值）
                      无结果返回空列表 []

        示例:
          users = db.query("SELECT id, username FROM users WHERE role = %s", ("user",))
          # => [{"id": 1, "username": "zhangsan"}, {"id": 2, "username": "lisi"}]

          single = db.query("SELECT * FROM users WHERE id = %s", (uid,))
          user = single[0] if single else None
        """
        cursor = self._get_cursor()
        cursor.execute(sql, params or ())
        rows = cursor.fetchall()

        # 转换为字典列表（如果游标返回的是元组）
        if rows and not isinstance(rows[0], dict):
            columns = [col[0] for col in cursor.description]
            return [dict(zip(columns, row)) for row in rows]

        return rows

    # ------------------------------------------------------------------
    # 查询单条记录
    # ------------------------------------------------------------------
    def query_one(self, sql, params=None):
        """
        执行 SELECT 查询并返回第一条记录

        参数:
          sql    (str): SQL 查询语句
          params (tuple/dict): 查询参数

        返回:
          dict | None: 第一条记录字典，无结果返回 None

        示例:
          user = db.query_one("SELECT * FROM users WHERE id = %s", (uid,))
        """
        rows = self.query(sql, params)
        return rows[0] if rows else None

    # ------------------------------------------------------------------
    # 增删改操作
    # ------------------------------------------------------------------
    def execute(self, sql, params=None):
        """
        执行 INSERT / UPDATE / DELETE 语句

        参数:
          sql    (str): SQL 语句（使用 %s 作为占位符）
          params (tuple/dict): 语句参数

        返回:
          int: 受影响的行数

        示例:
          affected = db.execute(
              "UPDATE users SET status = %s WHERE id = %s",
              ("frozen", user_id)
          )
          # affected 为被修改的行数
        """
        cursor = self._get_cursor()
        cursor.execute(sql, params or ())
        return cursor.rowcount

    # ------------------------------------------------------------------
    # 插入并返回自增ID
    # ------------------------------------------------------------------
    def insert(self, sql, params=None):
        """
        执行 INSERT 并返回自增主键 ID

        参数:
          sql    (str): INSERT 语句（使用 %s 占位符）
          params (tuple/dict): 插入参数

        返回:
          int: 新插入记录的自增 ID

        示例:
          new_id = db.insert(
              "INSERT INTO checkins (user_id, checkin_date) VALUES (%s, %s)",
              (1, "2025-01-01")
          )
        """
        cursor = self._get_cursor()
        cursor.execute(sql, params or ())
        return cursor.lastrowid

    # ------------------------------------------------------------------
    # 事务操作
    # ------------------------------------------------------------------
    def commit(self):
        """提交当前事务"""
        self._conn.commit()

    def rollback(self):
        """回滚当前事务"""
        self._conn.rollback()

    # ------------------------------------------------------------------
    # 获取原生游标（用于存储过程调用等高级操作）
    # ------------------------------------------------------------------
    def cursor(self):
        """
        获取原生 pymysql 游标（DictCursor）

        用于调用存储过程等需要原生游标的场景

        返回:
          pymysql.cursors.DictCursor
        """
        return self._conn.cursor(pymysql.cursors.DictCursor)

    # ------------------------------------------------------------------
    # 关闭连接，归还连接池
    # ------------------------------------------------------------------
    def close(self):
        """归还连接到连接池（不真正关闭 TCP 连接）"""
        if self._cursor:
            self._cursor.close()
            self._cursor = None
        if self._conn:
            self._conn.close()
            self._conn = None

    # ------------------------------------------------------------------
    # 内部：获取游标
    # ------------------------------------------------------------------
    def _get_cursor(self):
        """获取当前连接的游标（懒初始化）"""
        if self._cursor is None:
            self._cursor = self._conn.cursor(pymysql.cursors.DictCursor)
        return self._cursor

    # ------------------------------------------------------------------
    # 上下文管理器支持（with 语句）
    # ------------------------------------------------------------------
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            # 正常退出 → 自动提交
            self.commit()
        else:
            # 异常退出 → 自动回滚
            self.rollback()
        self.close()
        return False  # 不吞没异常


# =============================================================================
# 连接池管理器（单例模式）
# =============================================================================
class DatabasePool:
    """
    数据库连接池管理器（单例模式）

    使用 DBUtils.PooledDB 管理 pymysql 连接池，连接可复用，
    避免频繁创建/销毁数据库连接的开销。

    属性:
      _pool: PooledDB 实例（全局唯一）
    """

    _pool = None

    @classmethod
    def get_pool(cls, app=None):
        """
        获取连接池实例（首次调用时创建）

        参数:
          app (Flask): Flask 应用实例（用于读取配置）

        返回:
          PooledDB: 数据库连接池
        """
        if cls._pool is None:
            if app is None:
                app = current_app

            cls._pool = PooledDB(
                creator=pymysql,                       # 使用 pymysql 创建连接
                maxconnections=app.config.get("DB_POOL_MAX_CONNECTIONS", 20),
                mincached=app.config.get("DB_POOL_MIN_CACHED", 2),
                maxcached=app.config.get("DB_POOL_MAX_CACHED", 10),
                blocking=app.config.get("DB_POOL_BLOCKING", True),
                ping=app.config.get("DB_POOL_PING", 1),

                # --- PyMySQL 连接参数 ---
                host=app.config["DB_HOST"],
                port=app.config["DB_PORT"],
                user=app.config["DB_USER"],
                password=app.config["DB_PASSWORD"],
                database=app.config["DB_NAME"],
                charset=app.config["DB_CHARSET"],
                cursorclass=pymysql.cursors.DictCursor,  # 默认返回字典格式
                autocommit=False,                         # 手动控制事务
            )

        return cls._pool

    @classmethod
    def get_connection(cls):
        """
        从连接池获取一个数据库连接

        返回:
          pymysql.connections.Connection
        """
        pool = cls.get_pool()
        return pool.connection()


# =============================================================================
# 获取数据库操作对象（推荐：Flask g 级别复用）
# =============================================================================
def get_db():
    """
    获取 Database 数据库操作对象

    设计思路：
      - 同一请求内多次调用 get_db() 返回同一个连接（通过 Flask g 实现）
      - 请求结束时自动归还连接到连接池（通过 teardown 钩子实现）
      - 如果直接调用（非请求上下文），则每次创建新连接

    使用示例：
      from app.models.db import get_db

      @auth_bp.route("/profile")
      def profile():
          db = get_db()
          user = db.query_one("SELECT * FROM users WHERE id = %s", (session["user_id"],))
          return success(data=user)
    """
    # 检查是否在 Flask 请求上下文中
    try:
        if "db" not in g:
            conn = DatabasePool.get_connection()
            g.db = Database(conn)
        return g.db
    except RuntimeError:
        # 不在请求上下文中（如脚本、测试），直接创建连接
        conn = DatabasePool.get_connection()
        return Database(conn)


# =============================================================================
# 应用拆卸钩子：请求结束时自动归还连接
# =============================================================================
def close_db(error=None):
    """
    Flask teardown 钩子：请求结束时关闭数据库连接（归还连接池）

    在 create_app() 中注册：
        app.teardown_appcontext(close_db)
    """
    db = g.pop("db", None)
    if db is not None:
        db.close()
