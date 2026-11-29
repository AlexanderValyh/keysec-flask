from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Request, User

master_bp = Blueprint('master', __name__, url_prefix='/master')


def master_required(f):
    """Декоратор для проверки роли мастера или админа"""
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['master', 'admin']:
            flash('Доступ запрещен. Требуются права мастера.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function


@master_bp.route('/')
@login_required
@master_required
def dashboard():
    """Панель мастера"""
    if current_user.role == 'admin':
        # Админ видит все активные заявки
        requests = Request.query.filter(
            Request.status.in_(['new', 'in_progress'])
        ).order_by(Request.created_at.desc()).all()
    else:
        # Мастер видит: новые заявки + свои в работе
        requests = Request.query.filter(
            db.or_(
                Request.status == 'new',
                Request.master_id == current_user.id
            )
        ).order_by(Request.created_at.desc()).all()
    
    # Подготавливаем данные для шаблона
    requests_data = []
    for req in requests:
        client_info = None
        # Показываем ФИО и телефон клиента ТОЛЬКО если мастер принял заявку
        if req.master_id == current_user.id and req.status == 'in_progress':
            client = User.query.get(req.user_id)
            if client:
                client_info = {
                    'full_name': client.full_name,
                    'phone': client.get_phone()
                }
        
        requests_data.append({
            'request': req,
            'client': client_info,
            'address': req.get_address() if req.address else '[Адрес не указан]',
            'service_title': req.service.title if req.service else 'Неизвестно',
            'is_assigned': req.master_id == current_user.id
        })
    
    return render_template('master/dashboard.html', requests_data=requests_data)


@master_bp.route('/request/<int:request_id>/start', methods=['POST'])
@login_required
@master_required
def start_request(request_id):
    """Мастер берёт заявку в работу"""
    req = Request.query.get_or_404(request_id)

    if req.status != 'new':
        flash('Эта заявка уже не новая.', 'warning')
        return redirect(url_for('master.dashboard'))

    req.status = 'in_progress'
    req.master_id = current_user.id
    db.session.commit()

    flash(f'Заявка #{req.id} принята в работу. Теперь вы видите данные клиента.', 'success')
    return redirect(url_for('master.dashboard'))


@master_bp.route('/request/<int:request_id>/complete', methods=['POST'])
@login_required
@master_required
def complete_request(request_id):
    """Мастер завершает заявку"""
    req = Request.query.get_or_404(request_id)

    if req.master_id != current_user.id and current_user.role != 'admin':
        flash('Вы не можете завершить эту заявку.', 'danger')
        return redirect(url_for('master.dashboard'))

    if req.status != 'in_progress':
        flash('Заявка должна быть в статусе "В работе".', 'warning')
        return redirect(url_for('master.dashboard'))

    req.status = 'completed'
    req.anonymize()  # Механизм «Забвения»
    db.session.commit()

    flash(f'Заявка #{req.id} завершена. Данные клиента анонимизированы.', 'success')
    return redirect(url_for('master.dashboard'))