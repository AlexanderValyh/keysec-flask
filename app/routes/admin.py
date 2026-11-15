from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Request, User

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Простой декоратор для проверки роли админа
def admin_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Доступ запрещен. Требуются права администратора.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function


@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    # Получаем все заявки для админки
    requests = Request.query.order_by(Request.created_at.desc()).all()
    return render_template('admin/dashboard.html', requests=requests)


@admin_bp.route('/request/<int:request_id>/complete', methods=['POST'])
@login_required
@admin_required
def complete_request(request_id):
    req = Request.query.get_or_404(request_id)
    
    if req.status != 'completed':
        req.status = 'completed'
        # 🔥 МЕХАНИЗМ ЗАБВЕНИЯ: вызываем метод, который затирает ПДн
        req.anonymize()
        db.session.commit()
        flash(f'Заявка #{req.id} завершена. Конфиденциальные данные анонимизированы.', 'success')
    else:
        flash('Эта заявка уже завершена.', 'info')
        
    return redirect(url_for('admin.dashboard'))