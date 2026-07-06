from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from app.models import User

auth = Blueprint('auth', __name__)

# 登录页
@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('auth.profile'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if not user or not check_password_hash(user.password, password):
            flash('用户名或密码错误', 'error')
            return redirect(url_for('auth.login'))
        login_user(user)
        flash('登录成功', 'success')
        return redirect(url_for('auth.profile'))
    return render_template('auth/login.html')

# 注册页
@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('auth.profile'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        repwd = request.form.get('repwd')
        phone = request.form.get('phone')

        # 简单校验
        if len(username) < 4 or len(username) > 16:
            flash('用户名长度4-16位', 'error')
            return redirect(url_for('auth.register'))
        if len(password) < 6:
            flash('密码至少6位', 'error')
            return redirect(url_for('auth.register'))
        if password != repwd:
            flash('两次密码不一致', 'error')
            return redirect(url_for('auth.register'))
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'error')
            return redirect(url_for('auth.register'))

        # 创建用户
        new_user = User(
            username=username,
            password=generate_password_hash(password),
            phone=phone,
            create_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        from app import db
        db.session.add(new_user)
        db.session.commit()
        flash('注册成功，请登录', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html')

# 个人中心（修改资料）
@auth.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = current_user
    if request.method == 'POST':
        new_phone = request.form.get('phone')
        old_pwd = request.form.get('old_pwd')
        new_pwd = request.form.get('new_pwd')

        # 更新手机号
        user.phone = new_phone
        # 修改密码逻辑
        if old_pwd and new_pwd:
            if not check_password_hash(user.password, old_pwd):
                flash('原密码错误', 'error')
                return redirect(url_for('auth.profile'))
            if len(new_pwd) < 6:
                flash('新密码至少6位', 'error')
                return redirect(url_for('auth.profile'))
            user.password = generate_password_hash(new_pwd)

        from app import db
        db.session.commit()
        flash('信息保存成功', 'success')
        return redirect(url_for('auth.profile'))
    return render_template('auth/profile.html', user=user)

# 退出登录
@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('已退出登录', 'success')
    return redirect(url_for('auth.login'))