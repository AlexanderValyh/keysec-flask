from flask import Blueprint, render_template
from app.models import Service

# Создаем Blueprint (модуль маршрутов) для главной страницы
main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    # Пока просто показываем главную страницу
    # Позже здесь будет запрос к БД: services = Service.query.all()
    return render_template('main/index.html')