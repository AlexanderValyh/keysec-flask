import os
from flask import Flask
from dotenv import load_dotenv
from app.extensions import db, login_manager, bcrypt, csrf

load_dotenv()


def create_app():
    app = Flask(__name__)

    # === КОНФИГУРАЦИЯ ===
    app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['WTF_CSRF_ENABLED'] = True

    # 🔒 Безопасные cookies (Этап 3.3 методички)
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    # Secure=True только в production (HTTPS). В dev (http://localhost) отключаем.
    app.config['SESSION_COOKIE_SECURE'] = os.getenv('FLASK_ENV') == 'production'

    # === ИНИЦИАЛИЗАЦИЯ РАСШИРЕНИЙ ===
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    # === FLASK-LOGIN ===
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # === РЕГИСТРАЦИЯ BLUEPRINTS ===
    from app.routes.main import main_bp
    app.register_blueprint(main_bp)

    from app.routes.auth import auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.admin import admin_bp
    app.register_blueprint(admin_bp)

    from app.routes.master import master_bp  # 🔧 Роуты мастера
    app.register_blueprint(master_bp)
    # ===============================

    return app