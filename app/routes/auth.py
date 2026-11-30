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
        if User.query.filter_by(username=form.username.data).first():
            flash('Пользователь с таким логином уже существует', 'danger')
            return render_template('auth/register.html', form=form)

        user = User(
            role='client',
            username=form.username.data,
            full_name=form.full_name.data
        )
        user.set_password(form.password.data)
        user.set_phone(form.phone.data)

        db.session.add(user)
        db.session.commit()

        flash('Регистрация успешна! Теперь войдите в систему.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'master':
            return redirect(url_for('master.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('main.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()

        if user and user.check_password(form.password.data):
            # Проверяем, нужно ли сменить пароль
            if user.password_reset_required:
                login_user(user)
                flash('Ваш пароль был сброшен. Пожалуйста, создайте новый пароль.', 'warning')
                return redirect(url_for('auth.change_password'))
            
            login_user(user)
            flash(f'Добро пожаловать, {user.full_name}!', 'success')
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            elif user.role == 'master':
                return redirect(url_for('master.dashboard'))
            elif user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('main.index'))
        else:
            log = SecurityLog(
                user_id=user.id if user else None,
                action='failed_login',
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            flash('Неверный логин или пароль', 'danger')

    return render_template('auth/login.html', form=form)


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Смена пароля после сброса администратором"""
    if request.method == 'POST':
        password = request.form.get('password')
        password2 = request.form.get('password2')
        
        if not password or len(password) < 8:
            flash('Пароль должен содержать минимум 8 символов', 'danger')
            return render_template('auth/change_password.html')
        
        if password != password2:
            flash('Пароли не совпадают', 'danger')
            return render_template('auth/change_password.html')
        
        # Устанавливаем новый пароль
        current_user.set_password(password)
        current_user.password_reset_required = False
        db.session.commit()
        
        flash('Пароль успешно изменен!', 'success')
        
        # Редирект в зависимости от роли
        if current_user.role == 'master':
            return redirect(url_for('master.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('main.index'))
    
    return render_template('auth/change_password.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('main.index'))