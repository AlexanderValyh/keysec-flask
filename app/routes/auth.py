from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from app.extensions import db
from app.models import User, SecurityLog
from app.forms import RegisterForm, LoginForm

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = RegisterForm()
    if form.validate_on_submit():
        # Проверка уникальности логина
        if User.query.filter_by(username=form.username.data).first():
            flash('Пользователь с таким логином уже существует', 'danger')
            return render_template('auth/register.html', form=form)

        user = User(
            role='client',
            username=form.username.data,
            full_name=form.full_name.data
        )
        user.set_password(form.password.data)   # 🔐 Bcrypt-хеширование
        user.set_phone(form.phone.data)         # 🔒 Fernet-шифрование телефона

        db.session.add(user)
        db.session.commit()

        flash('Регистрация успешна! Теперь войдите в систему.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()

        if user and user.check_password(form.password.data):
            login_user(user)
            flash(f'Добро пожаловать, {user.full_name}!', 'success')
            return redirect(request.args.get('next') or url_for('main.index'))
        else:
            # 🛡️ Логируем неудачную попытку входа (журнал ИБ)
            log = SecurityLog(
                user_id=user.id if user else None,
                action='failed_login',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            flash('Неверный логин или пароль', 'danger')

    return render_template('auth/login.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('main.index'))