# 🏋️ 体育健身指导平台

> **Sports Fitness Guidance Platform**  
> Python + Flask + MySQL 全栈 Web 应用 | 8人协作开发  
> 2025-2026学年第2学期 · 数据库原理课程设计

---

> 📖 **新手必读**：[团队协作操作指南 (COLLABORATION_GUIDE.md)](COLLABORATION_GUIDE.md) — 每人只需要看自己角色的章节即可上手开发

## 📋 目录

- [1. 项目简介](#1-项目简介)
- [2. 技术栈](#2-技术栈)
- [3. 项目结构](#3-项目结构)
- [4. 8人分工表](#4-8人分工表)
- [5. 数据库设计](#5-数据库设计)
- [6. 环境搭建](#6-环境搭建)
- [7. 启动项目](#7-启动项目)
- [8. Git 分支策略](#8-git-分支策略)
- [9. 代码规范](#9-代码规范)
- [10. API 接口约定](#10-api-接口约定)

---

## 1. 项目简介

体育健身指导平台是一个面向健身爱好者的 Web 全栈应用，包含**前台用户端**和**后台管理端**两大板块。

### 前台功能

| 模块 | 功能 |
|------|------|
| 个人中心 | 注册/登录/注销、个人资料编辑、头像上传、运动打卡、数据统计 |
| 教学内容 | 分类导航、内容列表/详情、模糊搜索、收藏/点赞 |
| 问答社区 | 发布提问、问答广场（置顶/分类/排序）、回复、最佳答案 |

### 后台功能

| 模块 | 功能 |
|------|------|
| 内容管理 | 分类CRUD、内容发布/编辑/下架、文件上传、操作日志 |
| 系统监管 | 用户冻结/解冻/重置密码/分配角色、问答审核/置顶、留言审核/回复 |
| 留言与日志 | 前台留言、留言管理、操作日志查询（多条件筛选） |
| 统计看板 | 全站数据概览、注册/打卡趋势图、分类分布、排行榜 |

---

## 2. 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 后端框架 | Flask | 2.3.x |
| 数据库 | MySQL | 5.7+ |
| 数据库驱动 | PyMySQL | 1.1.x |
| 连接池 | DBUtils | 3.0.x |
| 密码加密 | Werkzeug Security | 2.3.x |
| 模板引擎 | Jinja2（Flask 内置） | 3.1.x |
| 前端 | 原生 HTML5 + CSS3 + JavaScript | - |
| 图表（可选） | ECharts / Chart.js | - |
| 测试 | Pytest | 7.4.x |

---

## 3. 项目结构

```
sports_fitness_platform/
│
├── app.py                          # Flask 主入口
├── config.py                       # 全局配置（数据库、上传、分页等）
├── requirements.txt                # Python 依赖列表
├── README.md                       # 本文件
│
├── app/
│   ├── __init__.py                 # Flask 工厂函数 + 蓝图注册 + 错误处理
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── db.py                   # 数据库连接池 + Database 操作类
│   │
│   ├── modules/                    # 业务模块（7个蓝图）
│   │   ├── auth/                   # 角色2：个人中心
│   │   │   ├── __init__.py         #   蓝图定义
│   │   │   ├── routes.py           #   路由（API + 页面）
│   │   │   └── templates/          #   模块专属模板
│   │   ├── content/                # 角色3：教学内容
│   │   ├── qa/                     # 角色4：问答社区
│   │   ├── admin_content/          # 角色5：后台内容管理
│   │   ├── admin_system/           # 角色6：系统监管
│   │   ├── admin_log/              # 角色7：留言与日志查询
│   │   └── stats/                  # 角色1：统计看板
│   │
│   ├── static/
│   │   ├── css/style.css           # 全局样式（CSS变量 + 工具类）
│   │   ├── js/main.js              # 全局JS（AJAX封装 + Toast + 工具函数）
│   │   └── uploads/                # 上传文件存储目录
│   │
│   └── templates/
│       └── base.html               # 公共基础模板（导航栏 + 页脚）
│
├── utils/                          # 通用工具包（全组共用）
│   ├── __init__.py
│   ├── response.py                 # success() / error() / paginate()
│   ├── auth.py                     # @login_required / @role_required / hash_password()
│   ├── upload.py                   # upload_file() / delete_upload_file()
│   └── logger.py                   # log_operation() 操作日志记录
│
└── db/
    ├── schema.sql                  # 完整建表脚本（10表 + 视图 + 存储过程 + 触发器 + 权限）
    └── test_data.sql               # 测试数据（每表5-10条）
```

---

## 4. 8人分工表

| 角色 | 姓名 | 负责模块 | 涉及数据表 | 主要任务 |
|:---:|------|----------|------------|----------|
| **1** | （组长） | 数据库架构 + 统计看板 | 全部10张表 | E-R图、建表脚本、视图/存储过程/触发器、权限管理、全站统计看板、Git分支合并、代码审查 |
| **2** | | 前台-个人中心 | users, checkins | 注册/登录/注销、个人资料编辑、头像上传、运动打卡、数据汇总 |
| **3** | | 前台-教学内容 | categories, contents, favorites, likes | 分类导航、内容列表/详情、模糊搜索、收藏/点赞切换、我的收藏 |
| **4** | | 前台-问答模块 | questions, answers | 发布提问、问答列表（置顶/排序/筛选）、回复、标记最佳答案 |
| **5** | | 后台-内容管理 | categories, contents, logs | 分类CRUD、内容发布/编辑/下架、文件上传、Excel导入导出（加分）、操作日志 |
| **6** | | 后台-系统监管 | users, questions, messages | 用户冻结/解冻、重置密码、分配角色、问答审核/置顶、留言审核/回复 |
| **7** | | 后台-留言与日志 | messages, logs | 前台留言、留言管理、操作日志查询（多条件筛选） |
| **8** | | 测试+文档 | 全部 | 测试用例编写、功能测试、触发器/存储过程验证、课程设计文档撰写 |

> 💡 **建议联系方式填入上表**，便于团队成员协作沟通。

---

## 5. 数据库设计

### 5.1 数据表（10张）

| 序号 | 表名 | 说明 | 主要字段 |
|:---:|------|------|----------|
| 1 | `users` | 用户表 | id, username, password(哈希), email, phone, gender, height, weight, fitness_goal, role, status, avatar |
| 2 | `categories` | 健身分类表 | id, name, description, sort_order, status |
| 3 | `contents` | 教学内容表 | id, category_id(FK), title, content_type, cover_image, video_url, content_text, view_count, favorite_count, like_count, status |
| 4 | `favorites` | 收藏表 | id, user_id(FK), content_id(FK), UNIQUE(user_id, content_id) |
| 5 | `likes` | 点赞表 | id, user_id(FK), content_id(FK), UNIQUE(user_id, content_id) |
| 6 | `questions` | 问答表 | id, user_id(FK), title, content, category_id, view_count, answer_count, is_top, status |
| 7 | `answers` | 问答回复表 | id, question_id(FK), user_id(FK), content, is_best, status |
| 8 | `checkins` | 运动打卡表 | id, user_id(FK), checkin_date, exercise_type, duration, calories, note |
| 9 | `messages` | 留言表 | id, user_id(FK), content, status(pending/approved/rejected), reply_content |
| 10 | `logs` | 操作日志表 | id, user_id(FK), action, target_type, target_id, detail, ip_address |

### 5.2 数据库高阶对象

| 类型 | 名称 | 说明 |
|------|------|------|
| 视图 | `v_user_profile` | 用户综合信息（含打卡数、收藏数、提问数） |
| 视图 | `v_content_stats` | 教学内容统计（含实际收藏数、点赞数） |
| 存储过程 | `sp_user_checkin_stats` | 按年/月统计用户打卡数据 |
| 触发器 | `tr_favorites_insert` | 新增收藏 → favorite_count + 1 |
| 触发器 | `tr_favorites_delete` | 删除收藏 → favorite_count - 1 |
| 触发器 | `tr_likes_insert` | 新增点赞 → like_count + 1 |
| 触发器 | `tr_likes_delete` | 取消点赞 → like_count - 1 |
| 全文索引 | `ft_contents_title` | ngram 分词，支持中文标题搜索 |

### 5.3 数据库用户（模拟角色）

| 用户名 | 密码 | 用途 |
|--------|------|------|
| `fitness_admin`@localhost | Admin@123456 | 管理员（全部权限） |
| `fitness_coach`@localhost | Coach@123456 | 教练（内容/问答/留言读写） |
| `fitness_app`@localhost | App@123456 | 应用连接（基本CRUD） |

---

## 6. 环境搭建

### 6.1 前置要求

- **Python** >= 3.8（推荐 3.10+）
- **MySQL** >= 5.7（推荐 8.0+）
- **Git**（版本控制）

### 6.2 第一步：克隆项目

```bash
git clone <仓库地址>
cd sports_fitness_platform
```

### 6.3 第二步：创建 Python 虚拟环境

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

### 6.4 第三步：安装依赖

```bash
pip install -r requirements.txt
```

如果安装速度慢，可使用国内镜像：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 6.5 第四步：初始化数据库

```bash
# 登录 MySQL
mysql -u root -p

# 执行建表脚本（创建数据库 + 表 + 视图 + 存储过程 + 触发器 + 权限）
source db/schema.sql;

# 导入测试数据
source db/test_data.sql;

# 退出
exit;
```

### 6.6 第五步：修改配置文件

编辑 `config.py`，修改数据库连接信息：

```python
DB_HOST = "127.0.0.1"      # 数据库地址
DB_PORT = 3306              # 数据库端口
DB_USER = "fitness_app"     # 数据库用户名
DB_PASSWORD = "App@123456"  # 数据库密码
DB_NAME = "sports_fitness_db"
```

---

## 7. 启动项目

```bash
# 确保在项目根目录 & 虚拟环境已激活
python app.py
```

启动后访问：
- 前台首页：http://127.0.0.1:5000/
- 后台看板：http://127.0.0.1:5000/api/stats/dashboard
- 登录页面：http://127.0.0.1:5000/api/auth/login

### 测试账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | 123456 |
| 教练 | coach_li | 123456 |
| 普通用户 | zhangsan | 123456 |

> ⚠️ 测试数据中的密码哈希为占位符，首次使用前需通过注册接口或 Python 脚本创建真实密码哈希。

---

## 8. Git 分支策略

### 8.1 分支模型

```
main (主分支，只合并不直接提交)
  ├── develop (开发分支)
  │   ├── feature/role1-db-stats    (角色1：数据库+统计看板)
  │   ├── feature/role2-auth        (角色2：个人中心)
  │   ├── feature/role3-content     (角色3：教学内容)
  │   ├── feature/role4-qa          (角色4：问答社区)
  │   ├── feature/role5-admin-content (角色5：后台内容管理)
  │   ├── feature/role6-admin-system  (角色6：系统监管)
  │   ├── feature/role7-admin-log   (角色7：留言与日志)
  │   └── feature/role8-test        (角色8：测试文档)
  └── release/v1.0
```

### 8.2 工作流程

```bash
# 1. 从 develop 创建个人功能分支
git checkout develop
git pull origin develop
git checkout -b feature/role2-auth

# 2. 日常开发 & 提交
git add .
git commit -m "feat(auth): 实现用户注册接口"

# 3. 推送个人分支
git push origin feature/role2-auth

# 4. 在 GitHub/Gitee 上创建 Pull Request → 合并到 develop
# 组长负责 Code Review + 合并

# 5. 同步最新 develop
git checkout develop
git pull origin develop
```

### 8.3 Commit 规范

```
feat(模块): 新功能描述
fix(模块): 修复问题描述
docs: 文档更新
style: 代码格式调整
refactor: 重构
test: 测试相关
```

示例：
```
feat(auth): 实现用户注册接口，含密码加密和参数校验
fix(content): 修复收藏计数触发器未触发的bug
docs: 更新 README 环境搭建步骤
```

---

## 9. 代码规范

### 9.1 Python 命名规范

| 类型 | 规范 | 示例 |
|------|------|------|
| 变量/函数 | `snake_case` | `user_id`, `get_user_by_name()` |
| 类名 | `PascalCase` | `DatabasePool`, `UserService` |
| 常量 | `UPPER_SNAKE_CASE` | `MAX_PAGE_SIZE`, `DB_HOST` |
| 模块/文件名 | `snake_case` | `auth.py`, `admin_content/` |
| 私有成员 | `_leading_underscore` | `_get_cursor()`, `_pool` |

### 9.2 注释规范

**每个函数必须包含文档字符串（docstring）：**

```python
def upload_file(file, allowed_extensions=None, sub_dir=""):
    """
    安全上传文件到服务器

    参数:
      file               : Flask request.files 中的文件对象
      allowed_extensions : 允许的扩展名集合
      sub_dir           (str): 子目录名

    返回:
      dict: {"success": True/False, "url": "...", "msg": "..."}
    """
```

### 9.3 SQL 规范

- **SQL 关键字大写**：`SELECT`, `FROM`, `WHERE`, `INSERT INTO`, `JOIN`
- **表名/列名小写 + 下划线**：`user_id`, `favorite_count`
- **必须使用参数化查询**，禁止字符串拼接：

```python
# ✅ 正确：参数化查询
db.query("SELECT * FROM users WHERE id = %s", (user_id,))

# ❌ 错误：字符串拼接（SQL注入风险）
db.query(f"SELECT * FROM users WHERE id = {user_id}")
```

### 9.4 API 返回格式

```json
// 成功
{"code": 200, "data": {...}, "msg": "操作成功"}

// 失败
{"code": 400, "data": null, "msg": "参数错误"}

// 分页
{"code": 200, "data": {
    "page": 1, "page_size": 10, "total": 100,
    "total_pages": 10, "has_prev": false, "has_next": true,
    "items": [...]
}, "msg": "查询成功"}
```

---

## 10. API 接口约定

### 10.1 蓝图与 URL 前缀

| 模块 | 蓝图名称 | URL 前缀 | 负责人 |
|------|----------|----------|:------:|
| 个人中心 | `auth_bp` | `/api/auth` | 角色2 |
| 教学内容 | `content_bp` | `/api/content` | 角色3 |
| 问答社区 | `qa_bp` | `/api/qa` | 角色4 |
| 后台内容管理 | `admin_content_bp` | `/api/admin/content` | 角色5 |
| 系统监管 | `admin_system_bp` | `/api/admin/system` | 角色6 |
| 留言与日志 | `admin_log_bp` | `/api/admin/log` | 角色7 |
| 统计看板 | `stats_bp` | `/api/stats` | 角色1 |

### 10.2 HTTP 方法约定

| 方法 | 用途 | 示例 |
|------|------|------|
| `GET` | 查询数据 | `GET /api/content/list?page=1` |
| `POST` | 新增数据 | `POST /api/auth/login` |
| `PUT` | 修改数据 | `PUT /api/auth/password` |
| `DELETE` | 删除数据 | `DELETE /api/admin/content/categories/5` |

### 10.3 鉴权说明

- 需要登录的接口：添加 `@login_required` 装饰器
- 需要管理员权限：添加 `@role_required(['admin'])` 装饰器
- 登录状态通过 Flask Session 维护（Cookie-based）

---

## 📌 快速链接

- Flask 文档：https://flask.palletsprojects.com/
- Jinja2 文档：https://jinja.palletsprojects.com/
- PyMySQL 文档：https://pymysql.readthedocs.io/
- ECharts 文档：https://echarts.apache.org/zh/index.html

---

## 📝 更新日志

| 日期 | 版本 | 说明 |
|------|------|------|
| 2025-07-06 | v1.0.0 | 项目框架初始化，10张表建表脚本、7个模块蓝图、工具包、前端基础 |

---

> 🎯 **目标**：4周内完成全部模块开发、测试和文档撰写，交付一个完整可运行的体育健身指导平台！
