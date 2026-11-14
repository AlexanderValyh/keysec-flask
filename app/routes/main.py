from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Service, Request
from app.forms import RequestForm

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('main/index.html')

@main_bp.route('/services')
def services():
    services = Service.query.all()
    return render_template('main/services.html', services=services)

@main_bp.route('/request/new', methods=['GET', 'POST'])
@login_required  # 🔒 Защита: только авторизованный пользователь может создать заявку
def create_request():
    form = RequestForm()
    
    # Заполняем выпадающий список услугами из БД
    form.service_id.choices = [(s.id, f"{s.title} - {s.price} руб.") for s in Service.query.all()]

    if form.validate_on_submit():
        # Создаем новую заявку
        new_request = Request(
            user_id=current_user.id,
            service_id=form.service_id.data,
            status='new'
        )
        
        # 🔒 ШИФРОВАНИЕ "НА ЛЕТУ" (Этап 3.2 методички)
        # Адрес и документ шифруются библиотекой cryptography перед записью в БД
        new_request.set_secure_data(
            address_plain=form.address.data,
            doc_plain=form.document_proof.data if form.document_proof.data else None
        )
        
        db.session.add(new_request)
        db.session.commit()
        
        flash('Заявка успешно создана и зашифрована! Мастер скоро свяжется с вами.', 'success')
        return redirect(url_for('main.index'))

    return render_template('main/create_request.html', form=form)