import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.extensions import db
from app.models import User

app = create_app()

with app.app_context():
    print("🔍 Ищем пользователей в базе данных...")
    
    # Берем самого первого пользователя в таблице
    user = User.query.first()
    
    if user:
        user.role = 'admin'
        user.set_password('Admin123!')  # Устанавливаем гарантированно рабочий хеш
        db.session.commit()
        print(f"✅ УСПЕХ!")
        print(f"👤 Пользователь: '{user.username}' (ФИО: {user.full_name})")
        print(f"🔑 Новый пароль для входа: Admin123!")
        print(f"🛡️ Роль изменена на: {user.role}")
    else:
        print("⚠️ База данных пуста. Создаем нового суперадмина...")
        admin = User(
            role='admin',
            username='superadmin',
            full_name='Главный Администратор'
        )
        admin.set_password('Admin123!')
        admin.set_phone('+79990000000')
        db.session.add(admin)
        db.session.commit()
        print("✅ Создан новый админ: логин 'superadmin', пароль 'Admin123!'")