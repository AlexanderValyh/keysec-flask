from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Request, User, Service

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    """Декоратор для проверки роли администратора"""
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
    """Панель администратора: все заявки с расшифрованными данными"""
    requests = Request.query.order_by(Request.created_at.desc()).all()
    
    # Подготавливаем данные с расшифрованными адресами и именами клиентов
    requests_data = []
    for req in requests:
        client = User.query.get(req.user_id)
        service = Service.query.get(req.service_id)
        
        requests_data.append({
            'request': req,
            'client_name': client.full_name if client else 'Неизвестно',
            'client_phone': client.get_phone() if client else 'Неизвестно',
            'service_title': service.title if service else 'Неизвестно',
            'address': req.get_address() if req.address else '[Адрес не указан]',
            'document': req.get_document() if req.document_proof else '[Документ не указан]'
        })
    
    return render_template('admin/dashboard.html', requests_data=requests_data)


@admin_bp.route('/request/<int:request_id>/complete', methods=['POST'])
@login_required
@admin_required
def complete_request(request_id):
    """Завершить заявку + анонимизация ПДн"""
    req = Request.query.get_or_404(request_id)

    if req.status != 'completed':
        req.status = 'completed'
        req.anonymize()  # 🔒 Механизм «Забвения»
        db.session.commit()
        flash(f'Заявка #{req.id} завершена. Конфиденциальные данные анонимизированы.', 'success')
    else:
        flash('Эта заявка уже завершена.', 'info')

    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/request/<int:request_id>/hard-delete', methods=['POST'])
@login_required
@admin_required
def hard_delete_request(request_id):
    """Полное удаление конфиденциальных данных из БД (NULL)"""
    req = Request.query.get_or_404(request_id)

    if req.address or req.document_proof:
        req.hard_delete()
        db.session.commit()
        flash(f'Заявка #{req.id}: адрес и документы полностью удалены из БД.', 'success')
    else:
        flash('Данные уже удалены.', 'info')

    return redirect(url_for('admin.dashboard'))