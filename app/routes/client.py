from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Request, Service, User
from app.extensions import db

client_bp = Blueprint('client', __name__, url_prefix='/client')


@client_bp.route('/cabinet')
@login_required
def cabinet():
    """Личный кабинет клиента"""
    if current_user.role != 'client':
        flash('Доступ запрещен.', 'danger')
        return redirect(url_for('main.index'))
    
    # Получаем все заявки клиента
    requests = Request.query.filter_by(user_id=current_user.id).order_by(Request.created_at.desc()).all()
    
    # Для каждой заявки получаем расшифрованные данные и информацию о мастере
    requests_data = []
    for req in requests:
        master_info = None
        if req.master_id:
            master = User.query.get(req.master_id)
            if master:
                master_info = {
                    'full_name': master.full_name,
                    'phone': master.get_phone() if master.phone else 'Не указан'
                }
        
        # Проверяем, есть ли адрес (если админ удалил ПДн — будет None)
        address_display = '[Адрес удалён администратором]'
        if req.address:
            address_display = req.get_address() if req.master_id else '[Адрес будет показан после назначения мастера]'
        
        requests_data.append({
            'request': req,
            'service': Service.query.get(req.service_id),
            'master': master_info,
            'address': address_display,
            'status_text': {
                'new': 'Новая (ожидает назначения мастера)',
                'in_progress': 'В работе (мастер едет к вам)',
                'completed': 'Выполнена',
                'cancelled': 'Отменена'
            }.get(req.status, req.status)
        })
    
    return render_template('client/cabinet.html', requests_data=requests_data)