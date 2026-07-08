from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from sqlalchemy import text
import json
from utils.upload import upload_file
# 适配你的项目数据库封装，不用ORM模型
from app.models import get_db

auth = Blueprint('auth', __name__, url_prefix="/api/auth")

# 1. 分级登录页面（按role跳转）
@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect("/api/auth/profile")
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        db = get_db()
        # 查询用户
        user = db.query("SELECT * FROM users WHERE username = %s", (username,)).fetchone()
        # 用户不存在
        if not user:
            flash('用户名或密码错误', 'error')
            return redirect("/api/auth/login")
        # 账户冻结校验
        user_id, uname, pwd, phone, ctime, role, status, avatar, realname, email, gender, age, height, weight, goal = user
        if status == "frozen":
            flash("账户已被冻结,请联系管理员", "error")
            return redirect("/api/auth/login")
        # 密码校验
        if not check_password_hash(pwd, password):
            flash('用户名或密码错误', 'error')
            return redirect("/api/auth/login")

        # 封装登录用户对象
        class LoginUser:
            def __init__(self, data):
                self.id = data[0]
                self.username = data[1]
                self.password = data[2]
                self.phone = data[3]
                self.create_time = data[4]
                self.role = data[5]
                self.status = data[6]
                self.avatar = data[7]
                self.real_name = data[8]
                self.email = data[9]
                self.gender = data[10]
                self.age = data[11]
                self.height = data[12]
                self.weight = data[13]
                self.fitness_goal = data[14]
            def get_id(self):
                return str(self.id)

        login_user(LoginUser(user))
        flash('登录成功', 'success')
        # 分级角色跳转
        if role == "admin":
            return redirect("/api/stats/dashboard")
        elif role == "coach":
            return redirect("/api/admin/content/contents")
        else:
            return redirect("/api/auth/profile")
    return render_template('auth/login.html')

# 2. 注册页面
@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect("/api/auth/profile")
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        repwd = request.form.get('repwd')
        phone = request.form.get('phone')

        # 基础校验
        if len(username) < 4 or len(username) > 16:
            flash('用户名长度4-16位', 'error')
            return redirect("/api/auth/register")
        if len(password) < 6:
            flash('密码至少6位', 'error')
            return redirect("/api/auth/register")
        if password != repwd:
            flash('两次密码不一致', 'error')
            return redirect("/api/auth/register")
        # 判断用户名是否重复
        db = get_db()
        exist = db.query("SELECT id FROM users WHERE username = %s", (username,)).fetchone()
        if exist:
            flash('用户名已存在', 'error')
            return redirect("/api/auth/register")
        # 插入新用户
        insert_sql = """
        INSERT INTO users (username, password, phone, create_time, role, status, avatar, real_name, email, gender, age, height, weight, fitness_goal)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        db.query(insert_sql, (
            username,
            generate_password_hash(password),
            phone,
            now,
            "user",
            "normal",
            "", "", "", "", None, None, None, ""
        ))
        db.commit()
        flash('注册成功，请登录', 'success')
        return redirect("/api/auth/login")
    return render_template('auth/register.html')

# 3. 个人中心HTML页面（资料编辑）
@auth.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = current_user
    if request.method == 'POST':
        new_phone = request.form.get('phone')
        real_name = request.form.get('real_name')
        email = request.form.get('email')
        gender = request.form.get('gender')
        age = request.form.get('age')
        height = request.form.get('height')
        weight = request.form.get('weight')
        fitness_goal = request.form.get('fitness_goal')
        old_pwd = request.form.get('old_pwd')
        new_pwd = request.form.get('new_pwd')

        db = get_db()
        # 更新基础资料
        update_sql = """
        UPDATE users SET phone=%s, real_name=%s, email=%s, gender=%s, age=%s, height=%s, weight=%s, fitness_goal=%s
        WHERE id = %s
        """
        db.query(update_sql, (
            new_phone, real_name, email, gender, age, height, weight, fitness_goal, user.id
        ))
        # 修改密码逻辑
        if old_pwd and new_pwd:
            # 查询原密码
            pwd_row = db.query("SELECT password FROM users WHERE id = %s", (user.id,)).fetchone()
            if not check_password_hash(pwd_row[0], old_pwd):
                flash('原密码错误', 'error')
                return redirect("/api/auth/profile")
            if len(new_pwd) < 6:
                flash('新密码至少6位', 'error')
                return redirect("/api/auth/profile")
            db.query("UPDATE users SET password=%s WHERE id=%s", (generate_password_hash(new_pwd), user.id))
        db.commit()
        flash('信息保存成功', 'success')
        return redirect("/api/auth/profile")
    return render_template('auth/profile.html', user=user)

# 4. 注销改为仅POST请求（安全改造）
@auth.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    flash('已退出登录', 'success')
    return redirect("/api/auth/login")

# ====================== 打卡功能 ======================
# 提交运动打卡 POST /api/auth/checkin
@auth.route('/checkin', methods=['POST'])
@login_required
def checkin():
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form
    user_id = current_user.id
    checkin_date = data.get("checkin_date")
    exercise_type = data.get("exercise_type")
    duration = data.get("duration")
    calories = data.get("calories")
    note = data.get("note", "")
    if not checkin_date:
        return jsonify({"code": 400, "data": None, "msg": "打卡日期必填"})
    db = get_db()
    insert_sql = """
    INSERT INTO checkins (user_id, checkin_date, exercise_type, duration, calories, note)
    VALUES (%s, %s, %s, %s, %s, %s)
    """
    db.query(insert_sql, (user_id, checkin_date, exercise_type, duration, calories, note))
    db.commit()
    return jsonify({"code": 200, "data": None, "msg": "打卡成功"})

# 打卡统计（调用存储过程） GET /api/auth/checkin/stats
@auth.route('/checkin/stats', methods=['GET'])
@login_required
def checkin_stats():
    year = request.args.get("year", datetime.now().year, type=int)
    month = request.args.get("month", type=int)
    uid = current_user.id
    db = get_db()
    row = db.query("CALL sp_user_checkin_stats(%s, %s, %s)", (uid, year, month)).fetchone()
    res_data = {
        "total_days": row[0],
        "total_duration_minutes": row[1],
        "total_calories": row[2],
        "exercise_types": row[3]
    }
    return jsonify({"code": 200, "data": res_data, "msg": "ok"})

# ====================== 头像上传接口 ======================
@auth.route('/avatar', methods=['POST'])
@login_required
def upload_avatar():
    avatar_file = request.files.get("avatar")
    if not avatar_file:
        return jsonify({"code": 400, "data": None, "msg": "请选择图片文件"})
    avatar_url = upload_file(avatar_file, sub_dir="avatars")
    db = get_db()
    db.query("UPDATE users SET avatar=%s WHERE id=%s", (avatar_url, current_user.id))
    db.commit()
    return jsonify({"code": 200, "data": {"url": avatar_url}, "msg": "上传成功"})

# ====================== 全套JSON API接口 ======================
# 获取用户完整JSON信息
@auth.route('/profile/json', methods=['GET'])
@login_required
def profile_json():
    u = current_user
    data = {
        "id": u.id,
        "username": u.username,
        "phone": u.phone,
        "email": u.email,
        "real_name": u.real_name,
        "gender": u.gender,
        "age": u.age,
        "height": u.height,
        "weight": u.weight,
        "fitness_goal": u.fitness_goal,
        "avatar": u.avatar,
        "role": u.role,
        "status": u.status,
        "create_time": u.create_time
    }
    return jsonify({"code": 200, "data": data, "msg": "ok"})

# JSON 修改完整资料 PUT
@auth.route('/profile/edit', methods=['PUT'])
@login_required
def edit_profile_json():
    if not request.is_json:
        return jsonify({"code": 400, "msg": "请求必须为JSON格式"})
    data = request.get_json()
    u = current_user
    db = get_db()
    update_fields = []
    params = []
    if "phone" in data:
        update_fields.append("phone=%s")
        params.append(data["phone"])
    if "email" in data:
        update_fields.append("email=%s")
        params.append(data["email"])
    if "real_name" in data:
        update_fields.append("real_name=%s")
        params.append(data["real_name"])
    if "gender" in data:
        update_fields.append("gender=%s")
        params.append(data["gender"])
    if "age" in data:
        update_fields.append("age=%s")
        params.append(data["age"])
    if "height" in data:
        update_fields.append("height=%s")
        params.append(data["height"])
    if "weight" in data:
        update_fields.append("weight=%s")
        params.append(data["weight"])
    if "fitness_goal" in data:
        update_fields.append("fitness_goal=%s")
        params.append(data["fitness_goal"])
    if not update_fields:
        return jsonify({"code": 400, "msg": "无需要修改的字段"})
    params.append(u.id)
    sql = f"UPDATE users SET {','.join(update_fields)} WHERE id=%s"
    db.query(sql, tuple(params))
    db.commit()
    return jsonify({"code": 200, "msg": "资料更新成功"})

# JSON 修改密码 PUT
@auth.route('/password', methods=['PUT'])
@login_required
def update_password_json():
    if not request.is_json:
        return jsonify({"code": 400, "msg": "请求必须为JSON格式"})
    data = request.get_json()
    old_pwd = data.get("old_pwd")
    new_pwd = data.get("new_pwd")
    if not old_pwd or not new_pwd:
        return jsonify({"code": 400, "msg": "新旧密码不能为空"})
    db = get_db()
    pwd_row = db.query("SELECT password FROM users WHERE id=%s", (current_user.id,)).fetchone()
    if not check_password_hash(pwd_row[0], old_pwd):
        return jsonify({"code": 400, "msg": "原密码错误"})
    if len(new_pwd) < 6:
        return jsonify({"code": 400, "msg": "新密码至少6位"})
    db.query("UPDATE users SET password=%s WHERE id=%s", (generate_password_hash(new_pwd), current_user.id))
    db.commit()
    return jsonify({"code": 200, "msg": "密码修改成功"})