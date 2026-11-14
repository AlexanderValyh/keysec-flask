import os
from flask import Flask
from dotenv import load_dotenv
from app.extensions import db, login_manager, bcrypt, csrf

# Загружаем переменные из файла .env
load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # === КОНФИГУРАЦИЯ ПРИЛОЖЕНИЯ ===
    app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['WTF_CSRF_ENABLED'] = True  # Включаем защиту от CSRF-атак (Этап 3 методички)

    # === ИНИЦИАЛИЗАЦИЯ РАСШИРЕНИЙ ===
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    # === НАСТРОЙКА FLASK-LOGIN ===
    from app.models import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # === ПОДКЛЮЧЕНИЕ МАРШРУТОВ (Blueprints) ===
    # Подключаем главную страницу
    from app.routes.main import main_bp
    app.register_blueprint(main_bp)
    
    # Позже здесь добавим:
    # from app.routes.auth import auth_bp
    # app.register_blueprint(auth_bp)
    # ===========================================

    return app