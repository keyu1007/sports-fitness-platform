# 🏋️ 体育健身指导平台 - 团队协作操作指南

> **适用对象**：全部 8 名团队成员
> **阅读顺序**：组长先读 → 全员必读 → 各自阅读自己角色的章节

---

## 📌 目录

- [一、组长必读：项目分发与汇总策略](#一组长必读项目分发与汇总策略)
- [二、全员必读：环境搭建（只需做一次）](#二全员必读环境搭建只需做一次)
- [三、各角色开发指南](#三各角色开发指南)
  - [角色1：组长/数据库架构师 + 统计看板](#角色1组长数据库架构师--统计看板)
  - [角色2：前台-个人中心模块](#角色2前台-个人中心模块)
  - [角色3：前台-教学内容模块](#角色3前台-教学内容模块)
  - [角色4：前台-问答模块](#角色4前台-问答模块)
  - [角色5：后台-内容管理](#角色5后台-内容管理)
  - [角色6：后台-系统监管](#角色6后台-系统监管)
  - [角色7：后台-留言与日志查询](#角色7后台-留言与日志查询)
  - [角色8：测试 + 文档工程师](#角色8测试--文档工程师)
- [四、代码提交与合并流程](#四代码提交与合并流程)
- [五、常见问题排查](#五常见问题排查)

---

## 一、组长必读：项目分发与汇总策略

### 1.1 推荐方案：Git 分支协作（⭐⭐⭐⭐⭐）

这是标准做法，强烈推荐。即使团队成员不熟悉 Git，花 30 分钟学一下基本操作，收益远大于手动拷贝文件。

**整体流程：**

```
第1天：组长初始化 Git 仓库，推送到 GitHub/Gitee，全员 clone
        ↓
第1-3周：每人每天 push 自己的分支，组长定期 Review
        ↓
第4周：组长逐分支合并到 develop，解决冲突，最终合并到 main
```

**具体步骤：**

#### Step 1：组长创建远程仓库（第一天）

```bash
# 在项目根目录
cd sports_fitness_platform
git init
git add .
git commit -m "init: 项目框架初始化，10张表+7模块蓝图+工具包"

# 推送到远程（任选一种）
# GitHub:
git remote add origin https://github.com/你的用户名/sports-fitness-platform.git
# 或 Gitee（国内更快）:
git remote add origin https://gitee.com/你的用户名/sports-fitness-platform.git

git branch -M main
git push -u origin main

# 创建 develop 分支
git checkout -b develop
git push -u origin develop
```

#### Step 2：全员克隆仓库

```bash
git clone <仓库地址>
cd sports_fitness_platform
git checkout develop
```

#### Step 3：每人创建自己的功能分支

```bash
# 角色1示例
git checkout -b feature/role1-db-stats

# 角色2示例
git checkout -b feature/role2-auth

# ...以此类推，分支名统一格式：feature/roleX-xxx
```

#### Step 4：第4周组长汇总

```bash
git checkout develop

# 逐个合并各分支
git merge feature/role2-auth
git merge feature/role3-content
# ...

# 解决冲突后推送
git push origin develop

# 最终合并到 main
git checkout main
git merge develop
git push origin main
```

---

### 1.2 备选方案：文件拷贝汇总（不推荐，仅作兜底）

如果实在用不了 Git，按以下流程操作：

```
第1天：组长把整个项目文件夹压缩，通过 QQ/网盘发给全员
        ↓
第1-3周：每人修改自己负责的文件
        ↓
第4周：每人把自己修改的文件发给组长，组长手动合并
```

**第4周组长汇总清单：**

| 收到谁的文件  | 要合并到项目哪里                          |
| ------------- | ----------------------------------------- |
| 角色2         | `app/modules/auth/` 整个文件夹          |
| 角色3         | `app/modules/content/` 整个文件夹       |
| 角色4         | `app/modules/qa/` 整个文件夹            |
| 角色5         | `app/modules/admin_content/` 整个文件夹 |
| 角色6         | `app/modules/admin_system/` 整个文件夹  |
| 角色7         | `app/modules/admin_log/` 整个文件夹     |
| 角色1（自己） | `app/modules/stats/` + `db/`          |
| 角色8         | 测试用例文件 + 课程设计文档               |

> ⚠️ **注意**：如果有人修改了公共文件（如 `utils/auth.py`、`config.py`、`app/__init__.py`），需要组长手动对比合并，非常容易出错。**这就是为什么推荐用 Git。**

---

## 二、全员必读：环境搭建（只需做一次）

### 2.1 安装 Python 和 MySQL

**Python**（要求 >= 3.8）：

- 下载地址：https://www.python.org/downloads/
- 安装时**勾选 "Add Python to PATH"**

**MySQL**（要求 >= 5.7）：

- 下载地址：https://dev.mysql.com/downloads/mysql/
- 记住自己设置的 root 密码

### 2.2 获取项目代码

```bash
# 方案A：Git（推荐）
git clone <仓库地址>
cd sports_fitness_platform

# 方案B：直接解压组长发的压缩包
# 解压后进入 sports_fitness_platform 文件夹
```

### 2.3 创建虚拟环境 + 安装依赖

```bash
# 1. 创建虚拟环境（只需做一次）
python -m venv venv

# 2. 激活虚拟环境
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. 安装依赖（只需做一次）
pip install -r requirements.txt

# 如果下载慢，用国内镜像：
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

> 💡 **每次开发前都要先激活虚拟环境**（你会看到命令行前面出现 `(venv)` 标识）

### 2.4 初始化数据库

```bash
# 用 root 账号登录 MySQL
mysql -u root -p

# 执行建表脚本
source db/schema.sql;

# 导入测试数据
source db/test_data.sql;

# 退出
exit;
```

### 2.5 修改数据库连接配置

打开 `config.py`，修改第 38-42 行：

```python
DB_HOST = "127.0.0.1"         # 数据库地址（本机就是 127.0.0.1）
DB_PORT = 3306                 # 端口（默认 3306）
DB_USER = "fitness_app"        # 数据库用户名
DB_PASSWORD = "App@123456"     # 数据库密码
DB_NAME = "sports_fitness_db"  # 数据库名称
```

> ⚠️ 如果 MySQL 的 root 密码不是 `123456`，先用 root 登录 MySQL 后执行：
>
> ```sql
> ALTER USER 'fitness_app'@'localhost' IDENTIFIED BY '你的新密码';
> FLUSH PRIVILEGES;
> ```
>
> 然后把 config.py 里的密码改成你设的新密码。

### 2.6 验证环境是否正常

```bash
python app.py
```

浏览器打开 http://127.0.0.1:5000/，看到平台首页就说明环境 OK。

---

## 三、各角色开发指南

> 📌 **通用原则**：
>
> 1. 你只需要修改**自己模块文件夹**的代码，**不要改别人的文件夹**
> 2. 如果确实需要改公共文件（utils/、config.py、app/__init__.py），先和组长沟通
> 3. 开发过程中随时可以运行 `python app.py` 测试你的接口

---

### 角色1：组长/数据库架构师 + 统计看板

#### 📂 你需要关心的文件夹

```
sports_fitness_platform/
├── db/
│   ├── schema.sql          ← 【你负责】建表脚本（已完成，可能需要微调）
│   └── test_data.sql       ← 【你负责】测试数据（可以补充更多）
├── app/modules/stats/
│   ├── __init__.py         ← 蓝图定义（不用改）
│   ├── routes.py           ← 【你负责】实现统计接口
│   └── templates/
│       └── dashboard.html  ← 【你负责】统计看板页面
├── app/__init__.py         ← 【组长负责】蓝图注册、全局配置
└── utils/                  ← 【组长负责】工具函数（已完成，可能需要补充）
```

#### 📝 你要实现的功能

| 功能         | 接口/页面                    | 说明                                 |
| ------------ | ---------------------------- | ------------------------------------ |
| 全站概览     | `GET /api/stats/overview`  | 用户总数、内容数、问答数、今日打卡等 |
| 内容统计     | `GET /api/stats/content`   | 分类分布、热门Top10                  |
| 用户统计     | `GET /api/stats/user`      | 注册趋势、打卡排行                   |
| 打卡统计     | `GET /api/stats/checkin`   | 每日打卡趋势                         |
| 统计看板页面 | `GET /api/stats/dashboard` | HTML页面，建议用 ECharts 图表        |

#### 🔧 开发步骤

1. 打开 `app/modules/stats/routes.py`，在 `TODO` 区域编写统计逻辑
2. 所有查询通过 `from app.models.db import get_db` 获取数据库连接
3. 使用 `from utils.response import success` 返回 JSON 数据
4. 打开 `app/modules/stats/templates/dashboard.html` 编写看板页面
5. ECharts 引入方式（在 HTML 的 `<head>` 中）：
   ```html
   <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
   ```

#### 📌 公共文件维护

如果发现 `utils/` 或 `db/schema.sql` 需要修改（比如加字段、加工具函数）：

1. 先在群里通知所有人
2. 修改完后在 Git 上提交，让大家 `git pull` 同步

---

### 角色2：前台-个人中心模块

#### 📂 你需要关心的文件夹

```
sports_fitness_platform/
└── app/modules/auth/
    ├── __init__.py             ← 蓝图定义（不用改）
    ├── routes.py               ← 【你负责】实现所有接口
    └── templates/
        ├── login.html          ← 【你负责】登录页面
        ├── register.html       ← 【你负责】注册页面
        └── profile.html        ← 【你负责】个人中心页面
```

#### 📝 你要实现的功能

| 功能         | 接口                        | 方法 | 需要登录 |
| ------------ | --------------------------- | ---- | :------: |
| 用户注册     | `/api/auth/register`      | POST |    ❌    |
| 用户登录     | `/api/auth/login`         | POST |    ❌    |
| 用户注销     | `/api/auth/logout`        | POST |    ✅    |
| 获取个人信息 | `/api/auth/profile`       | GET  |    ✅    |
| 修改密码     | `/api/auth/password`      | PUT  |    ✅    |
| 上传头像     | `/api/auth/avatar`        | POST |    ✅    |
| 编辑个人资料 | `/api/auth/profile`       | PUT  |    ✅    |
| 新增打卡     | `/api/auth/checkin`       | POST |    ✅    |
| 打卡统计     | `/api/auth/checkin/stats` | GET  |    ✅    |

#### 🔧 开发步骤

1. 打开 `app/modules/auth/routes.py`，找到 `TODO` 注释，开始写代码
2. 数据库查询示例：
   ```python
   from app.models.db import get_db
   from utils.auth import hash_password, verify_password, login_user

   @auth_bp.route("/register", methods=["POST"])
   def register():
       data = request.get_json()
       username = data.get("username")
       password = data.get("password")

       db = get_db()
       # 检查用户名是否已存在
       exist = db.query_one("SELECT id FROM users WHERE username = %s", (username,))
       if exist:
           return error(msg="用户名已存在", code=409)

       # 加密密码并插入
       hashed = hash_password(password)
       user_id = db.insert(
           "INSERT INTO users (username, password, role) VALUES (%s, %s, 'user')",
           (username, hashed)
       )
       db.commit()
       return success(data={"user_id": user_id}, msg="注册成功")
   ```
3. 模板页面继承 `base.html`：
   ```html
   {% extends "base.html" %}
   {% block title %}登录 - {{ app_name }}{% endblock %}
   {% block content %}
   <!-- 你的表单代码 -->
   {% endblock %}
   ```

#### 📌 涉及的数据库表

- `users` — 用户信息
- `checkins` — 打卡记录

> 💡 打卡统计推荐使用组长写好的存储过程 `sp_user_checkin_stats`

---

### 角色3：前台-教学内容模块

#### 📂 你需要关心的文件夹

```
sports_fitness_platform/
└── app/modules/content/
    ├── __init__.py                 ← 蓝图定义（不用改）
    ├── routes.py                   ← 【你负责】实现所有接口
    └── templates/
        ├── content_list.html       ← 【你负责】内容列表页面
        └── content_detail.html     ← 【你负责】内容详情页面
```

#### 📝 你要实现的功能

| 功能          | 接口                               | 方法 | 需要登录 |
| ------------- | ---------------------------------- | ---- | :------: |
| 分类导航列表  | `/api/content/categories`        | GET  |    ❌    |
| 内容分页列表  | `/api/content/list`              | GET  |    ❌    |
| 内容详情      | `/api/content/detail/<int:id>`   | GET  |    ❌    |
| 标题模糊搜索  | `/api/content/search`            | GET  |    ❌    |
| 收藏/取消收藏 | `/api/content/<int:id>/favorite` | POST |    ✅    |
| 点赞/取消点赞 | `/api/content/<int:id>/like`     | POST |    ✅    |
| 我的收藏列表  | `/api/content/my-favorites`      | GET  |    ✅    |

#### 🔧 关键代码提示

```python
# 模糊搜索——使用全文索引
db.query(
    "SELECT * FROM contents WHERE MATCH(title) AGAINST(%s IN BOOLEAN MODE) AND status='published'",
    (keyword,)
)

# 或使用 LIKE
db.query(
    "SELECT * FROM contents WHERE title LIKE %s AND status='published'",
    (f"%{keyword}%",)
)

# 收藏切换（检查是否已收藏 → INSERT 或 DELETE）
existing = db.query_one(
    "SELECT id FROM favorites WHERE user_id=%s AND content_id=%s",
    (user_id, content_id)
)
if existing:
    db.execute("DELETE FROM favorites WHERE id=%s", (existing["id"],))
else:
    db.execute("INSERT INTO favorites (user_id, content_id) VALUES (%s, %s)",
               (user_id, content_id))
db.commit()
# 触发器会自动更新 contents.favorite_count，你不需要手动改
```

#### 📌 涉及的数据库表

- `categories` — 分类（只读）
- `contents` — 教学内容
- `favorites` — 收藏关系
- `likes` — 点赞关系

> 💡 `favorite_count` 和 `like_count` 由触发器自动维护，你只管 INSERT/DELETE favorites 和 likes 表即可

---

### 角色4：前台-问答模块

#### 📂 你需要关心的文件夹

```
sports_fitness_platform/
└── app/modules/qa/
    ├── __init__.py             ← 蓝图定义（不用改）
    ├── routes.py               ← 【你负责】实现所有接口
    └── templates/
        ├── qa_list.html        ← 【你负责】问答广场页面
        └── qa_detail.html      ← 【你负责】问题详情页面
```

#### 📝 你要实现的功能

| 功能          | 接口                             | 方法 |    需要登录    |
| ------------- | -------------------------------- | ---- | :-------------: |
| 发布提问      | `/api/qa/question`             | POST |       ✅       |
| 问答广场列表  | `/api/qa/list`                 | GET  |       ❌       |
| 问题详情+回复 | `/api/qa/detail/<int:id>`      | GET  |       ❌       |
| 用户回复      | `/api/qa/<int:id>/answer`      | POST |       ✅       |
| 标记最佳答案  | `/api/qa/answer/<int:id>/best` | PUT  | ✅(教练/管理员) |

#### 🔧 关键代码提示

```python
# 问答列表：置顶优先 + 按热度或时间排序
sort_by = request.args.get("sort_by", "time")
order = "created_at DESC" if sort_by == "time" else "view_count DESC"

sql = f"""
    SELECT q.*, u.username, u.avatar
    FROM questions q
    JOIN users u ON q.user_id = u.id
    WHERE q.status = 'normal'
    ORDER BY q.is_top DESC, q.{order}
"""
# 注意：上面的 ORDER BY 字段是安全的（只有两种固定值），
# 如果 sort_by 可能来自用户输入，务必用 if/else 校验

# 标记最佳答案（需验证权限）
@qa_bp.route("/answer/<int:answer_id>/best", methods=["PUT"])
@login_required
def mark_best(answer_id):
    user = get_current_user()
    if user["role"] not in ("admin", "coach"):
        return error(msg="仅教练或管理员可标记最佳答案", code=403)
    # ...
```

#### 📌 涉及的数据库表

- `questions` — 问答帖子
- `answers` — 回复

---

### 角色5：后台-内容管理

#### 📂 你需要关心的文件夹

```
sports_fitness_platform/
└── app/modules/admin_content/
    ├── __init__.py                    ← 蓝图定义（不用改）
    ├── routes.py                      ← 【你负责】实现所有接口
    └── templates/
        ├── admin_categories.html      ← 【你负责】分类管理页面
        └── admin_contents.html        ← 【你负责】内容管理页面
```

#### 📝 你要实现的功能

| 功能                     | 接口                                       | 方法         |
| ------------------------ | ------------------------------------------ | ------------ |
| 分类列表/新增            | `/api/admin/content/categories`          | GET / POST   |
| 编辑/删除分类            | `/api/admin/content/categories/<int:id>` | PUT / DELETE |
| 内容列表/发布            | `/api/admin/content/contents`            | GET / POST   |
| 编辑/下架内容            | `/api/admin/content/contents/<int:id>`   | PUT          |
| 文件上传                 | `/api/admin/content/upload`              | POST         |
| _(加分)_ Excel导入导出 | `/api/admin/content/excel`               | GET / POST   |

#### 🔧 关键代码提示

```python
# 发布内容 + 写入操作日志（事务）
from utils.logger import log_operation

@admin_content_bp.route("/contents", methods=["POST"])
@role_required(["admin"])
def publish_content():
    data = request.get_json()
    db = get_db()
    try:
        # 插入内容
        content_id = db.insert(
            """INSERT INTO contents (category_id, title, content_type, content_text,
               cover_image, author, status, published_at)
               VALUES (%s,%s,%s,%s,%s,%s,'published',NOW())""",
            (data["category_id"], data["title"], data["content_type"],
             data.get("content_text"), data.get("cover_image"), data.get("author"))
        )
        # 写入操作日志（同一事务）
        log_operation(
            user_id=get_current_user()["id"],
            action="发布内容",
            target_type="content",
            target_id=content_id,
            detail=f"发布了教学内容《{data['title']}》"
        )
        db.commit()
        return success(data={"id": content_id}, msg="发布成功")
    except Exception as e:
        db.rollback()
        return error(msg=str(e))

# 文件上传
from utils.upload import upload_file

@admin_content_bp.route("/upload", methods=["POST"])
@role_required(["admin"])
def upload():
    file = request.files.get("file")
    result = upload_file(file, sub_dir="contents")
    if result["success"]:
        return success(data={"url": result["url"]})
    return error(msg=result["msg"])
```

#### 📌 涉及的数据库表

- `categories` — 分类
- `contents` — 内容
- `logs` — 操作日志

---

### 角色6：后台-系统监管

#### 📂 你需要关心的文件夹

```
sports_fitness_platform/
└── app/modules/admin_system/
    ├── __init__.py                  ← 蓝图定义（不用改）
    ├── routes.py                    ← 【你负责】实现所有接口
    └── templates/
        ├── admin_users.html         ← 【你负责】用户管理页面
        ├── admin_questions.html     ← 【你负责】问答审核页面
        └── admin_messages.html      ← 【你负责】留言审核页面
```

#### 📝 你要实现的功能

| 功能           | 接口                                            | 方法   |
| -------------- | ----------------------------------------------- | ------ |
| 用户列表       | `/api/admin/system/users`                     | GET    |
| 冻结/解冻用户  | `/api/admin/system/users/<int:id>/freeze`     | PUT    |
| 重置密码       | `/api/admin/system/users/<int:id>/password`   | PUT    |
| 分配角色       | `/api/admin/system/users/<int:id>/role`       | PUT    |
| 删除违规问答   | `/api/admin/system/questions/<int:id>`        | DELETE |
| 置顶/取消置顶  | `/api/admin/system/questions/<int:id>/top`    | PUT    |
| 留言审核列表   | `/api/admin/system/messages`                  | GET    |
| 通过/驳回/回复 | `/api/admin/system/messages/<int:id>/approve` | PUT    |

#### 🔧 关键代码提示

```python
# 所有接口都需要管理员权限
@admin_system_bp.route("/users/<int:uid>/freeze", methods=["PUT"])
@role_required(["admin"])
def freeze_user(uid):
    db = get_db()
    db.execute("UPDATE users SET status='frozen' WHERE id=%s AND role!='admin'", (uid,))
    db.commit()

    # 记录操作日志
    from utils.logger import log_operation
    log_operation(
        user_id=get_current_user()["id"],
        action="冻结用户",
        target_type="user",
        target_id=uid,
        detail=f"冻结了用户ID={uid}的账户"
    )
    return success(msg="已冻结")

# 重置密码
@admin_system_bp.route("/users/<int:uid>/password", methods=["PUT"])
@role_required(["admin"])
def reset_password(uid):
    from utils.auth import hash_password
    new_hash = hash_password("123456")  # 重置为默认密码
    db = get_db()
    db.execute("UPDATE users SET password=%s WHERE id=%s", (new_hash, uid))
    db.commit()
    return success(msg="密码已重置为 123456")
```

#### 📌 涉及的数据库表

- `users` — 用户
- `questions` — 问答
- `messages` — 留言

---

### 角色7：后台-留言与日志查询

#### 📂 你需要关心的文件夹

```
sports_fitness_platform/
└── app/modules/admin_log/
    ├── __init__.py                    ← 蓝图定义（不用改）
    ├── routes.py                      ← 【你负责】实现所有接口
    └── templates/
        ├── admin_log_messages.html    ← 【你负责】留言管理页面
        └── admin_log_logs.html        ← 【你负责】日志查询页面
```

#### 📝 你要实现的功能

| 功能         | 接口                        | 方法 | 需要登录 |
| ------------ | --------------------------- | ---- | :-------: |
| 用户发表留言 | `/api/admin/log/messages` | POST |    ✅    |
| 留言列表查询 | `/api/admin/log/messages` | GET  | ✅(admin) |
| 操作日志查询 | `/api/admin/log/logs`     | GET  | ✅(admin) |

#### 🔧 关键代码提示

```python
# 操作日志查询（多条件组合筛选）
@admin_log_bp.route("/logs", methods=["GET"])
@role_required(["admin"])
def query_logs():
    conditions = []
    params = []

    user_id = request.args.get("user_id")
    if user_id:
        conditions.append("l.user_id = %s")
        params.append(user_id)

    action = request.args.get("action")
    if action:
        conditions.append("l.action = %s")
        params.append(action)

    target_type = request.args.get("target_type")
    if target_type:
        conditions.append("l.target_type = %s")
        params.append(target_type)

    start_date = request.args.get("start_date")
    if start_date:
        conditions.append("l.created_at >= %s")
        params.append(start_date)

    end_date = request.args.get("end_date")
    if end_date:
        conditions.append("l.created_at <= %s")
        params.append(end_date + " 23:59:59")

    where = " AND ".join(conditions) if conditions else "1=1"

    sql = f"""
        SELECT l.*, u.username
        FROM logs l
        JOIN users u ON l.user_id = u.id
        WHERE {where}
        ORDER BY l.created_at DESC
    """

    db = get_db()
    rows = db.query(sql, tuple(params))
    return success(data=rows)
```

> ⚠️ 上面用了 f-string 拼接 SQL 结构，但 WHERE 条件部分使用了参数化查询 `%s`，所以是安全的

#### 📌 涉及的数据库表

- `messages` — 留言
- `logs` — 操作日志

---

### 角色8：测试 + 文档工程师

#### 📂 你需要关心的文件夹

```
sports_fitness_platform/
├── db/
│   ├── schema.sql           ← 测试触发器、存储过程、事务
│   └── test_data.sql        ← 【你负责】补充更多测试数据
├── tests/                   ← 【你负责】创建此目录，放测试脚本
└── docs/                    ← 【你负责】课程设计文档
```

#### 📝 你的任务

| 任务         | 说明                                                             |
| ------------ | ---------------------------------------------------------------- |
| 编写测试用例 | 用 Excel 列出：模块、功能点、操作步骤、预期结果、实际结果        |
| 功能测试     | 手动测试每个接口是否正常工作                                     |
| 验证触发器   | INSERT/DELETE favorites → 检查 contents.favorite_count 是否变化 |
| 验证存储过程 | CALL sp_user_checkin_stats(4, 2025, 7) → 检查返回结果           |
| 验证事务     | 模拟发布内容+日志写入，手动让日志写入失败，检查回滚              |
| 课程设计文档 | 按学校模板撰写（包含E-R图、表结构、功能说明、测试报告）          |

#### 🔧 触发器验证 SQL

```sql
-- 查看收藏前的内容统计
SELECT id, title, favorite_count FROM contents WHERE id = 1;

-- 张三收藏内容1（注意 user_id=4, content_id=1 可能已存在）
INSERT INTO favorites (user_id, content_id) VALUES (4, 1);

-- 再次查看，favorite_count 应该自动 +1
SELECT id, title, favorite_count FROM contents WHERE id = 1;

-- 取消收藏
DELETE FROM favorites WHERE user_id = 4 AND content_id = 1;

-- favorite_count 应该自动 -1
SELECT id, title, favorite_count FROM contents WHERE id = 1;
```

#### 🔧 存储过程验证 SQL

```sql
-- 统计张三（user_id=4）在 2025年7月的打卡数据
CALL sp_user_checkin_stats(4, 2025, 7);

-- 统计张三 2025年全年的打卡数据
CALL sp_user_checkin_stats(4, 2025, NULL);
```

---

## 四、代码提交与合并流程

### 4.1 每日工作流程（Git 方案）

```bash
# 1. 早上开始工作：同步最新代码
git checkout develop
git pull origin develop
git checkout 你的分支名
git merge develop           # 把别人的更新合并到你的分支

# 2. 开发中...
# （写代码、测试）

# 3. 下班前提交
git add .
git commit -m "feat(模块名): 今天做了什么"
git push origin 你的分支名

# 示例：
git commit -m "feat(auth): 完成用户注册和登录接口"
```

### 4.2 Commit 信息规范

```
feat(模块): 新增了什么功能
fix(模块): 修复了什么 bug
refactor(模块): 重构了什么代码
docs: 文档更新
```

示例：

```
feat(auth): 实现注册接口，含密码加密和参数校验
feat(content): 完成内容列表分页和分类筛选
fix(qa): 修复回复计数未更新的 bug
```

### 4.3 第4周组长汇总

```
组长操作清单：
□ 检查各分支代码，确认没有语法错误
□ 逐个合并到 develop
□ 解决冲突（如果有两人同时改了同一个文件）
□ 运行全流程测试
□ 合并到 main
□ 提交最终版本
```

---

## 五、常见问题排查

### Q1: `python app.py` 报错 `ModuleNotFoundError: No module named 'flask'`

**原因**：没装依赖，或虚拟环境没激活。

**解决**：

```bash
# 确认虚拟环境已激活（命令行前面有 (venv) 标识）
# 如果没有，先激活：
venv\Scripts\activate

# 然后安装：
pip install -r requirements.txt
```

### Q2: 数据库连接失败 `Can't connect to MySQL server`

**原因**：MySQL 没启动，或 config.py 配置错误。

**解决**：

1. 确认 MySQL 服务已启动（任务管理器 → 服务 → MySQL 状态是否"正在运行"）
2. 检查 `config.py` 中的 DB_HOST、DB_USER、DB_PASSWORD 是否正确
3. 尝试用命令行测试：`mysql -u fitness_app -p`

### Q3: 注册/登录报 500 错误

**原因**：密码哈希相关，通常是因为 werkzeug 版本问题。

**解决**：

```bash
pip install Werkzeug==2.3.7
```

### Q4: 我的接口返回 404

**可能原因**：

1. URL 写错了 — 检查蓝图前缀 + 路由路径
2. route 装饰器没生效 — 确认 `routes.py` 中 `@xxx_bp.route(...)` 的 `xxx_bp` 是否与 `__init__.py` 中的蓝图名称一致

**每个模块的 URL 前缀对照**：

```
/auth/xxx         → /api/auth/xxx
/content/xxx      → /api/content/xxx
/qa/xxx           → /api/qa/xxx
/xxx              → /api/admin/content/xxx
/xxx              → /api/admin/system/xxx
/xxx              → /api/admin/log/xxx
/xxx              → /api/stats/xxx
```

### Q5: `get_db()` 报错或连接超时

**原因**：数据库连接池可能用完了。

**解决**：检查是否每次用完都忘了调 `db.commit()` 或是否在循环中反复调用 `get_db()`。同一个请求内多次调用 `get_db()` 返回的是同一个连接，不会有问题。

---

## 📞 团队沟通建议

1. **建一个微信群/QQ群**，日常问题群里沟通
2. **组长每天检查一次大家的分支**，及时发现并解决问题
3. **遇到公共文件需要修改时**（如 utils/、config.py），先群里通知再改
4. **第3周末**全员做一次集成测试，把各模块拼起来看能不能跑通
5. **第4周**留给测试、文档和答辩准备

---

> 🎯 **祝大家开发顺利！有任何问题随时在群里沟通。**
