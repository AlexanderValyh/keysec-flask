import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.extensions import db
from app.models import User

app = create_app()

with app.app_context():
    # Ищем пользователя по ТЕКУЩЕМУ имени в базе
    user = User.query.filter_by(username='admin_test').first()
    
    if user:
        user.role = 'admin'
        user.set_password('Admin123!')  # Устанавливаем новый пароль
        db.session.commit()
        print(f"✅ Готово! Логин: '{user.username}', Пароль: 'Admin123!'")
    else:
        print("❌ Пользователь admin_test не найден")