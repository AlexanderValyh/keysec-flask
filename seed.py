"""
Полный сид БД для KeySec: пользователи, услуги, заявки, security_logs.
Запуск: python seed.py
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()
from cryptography.fernet import Fernet

from app import create_app
from app.extensions import db
from app.models import User, Service, Request, SecurityLog
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker('ru_RU')
f = Fernet(os.getenv('ENCRYPTION_KEY').encode())

app = create_app()

def encrypt(text):
    return f.encrypt(text.encode()).decode()

with app.app_context():
    # === ОЧИСТКА ===
    db.drop_all()
    db.create_all()
    print("[✓] База данных очищена и пересоздана")

    # === УСЛУГИ ===
    services_data = [
        ('Вскрытие квартирного замка', 1500, 'Аварийное вскрытие без повреждения двери'),
        ('Вскрытие автомобильного замка', 2000, 'Вскрытие авто без повреждения кузова'),
        ('Изготовление ключа по замку', 800, 'Дубликат ключа по образцу'),
        ('Замена личинки замка', 1200, 'Установка новой личинки с 2 ключами'),
        ('Вскрытие сейфа', 3000, 'Аварийное вскрытие сейфов всех типов'),
    ]
    services = []
    for title, price, desc in services_data:
        s = Service(title=title, price=price, description=desc)
        db.session.add(s)
        services.append(s)
    db.session.commit()
    print(f"[✓] Создано {len(services)} услуг")

    # === ПОЛЬЗОВАТЕЛИ ===
    # 3 админа
    admins = []
    for i in range(3):
        u = User(username=f'admin{i+1}', full_name=f'Администратор {i+1}', role='admin')
        u.set_password('Admin12345!')
        u.phone = encrypt(f'+7 900 000 00 {i+1:02d}')
        db.session.add(u)
        admins.append(u)

    # 15 мастеров
    masters = []
    for i in range(15):
        u = User(username=f'master{i+1}', full_name=fake.name(), role='master')
        u.set_password('Master12345!')
        u.phone = encrypt(f'+7 900 {100+i} {random.randint(10,99)} {random.randint(10,99)}')
        db.session.add(u)
        masters.append(u)

    # 200 клиентов
    clients = []
    for i in range(200):
        u = User(username=f'client{i+1}', full_name=fake.name(), role='client')
        u.set_password('Client12345!')
        u.phone = encrypt(f'+7 {random.randint(900,999)} {random.randint(100,999)} {random.randint(10,99)} {random.randint(10,99)}')
        db.session.add(u)
        clients.append(u)

    # 3 тестовых (для демонстрации)
    test_users = [
        ('test_client', 'Test12345!', 'Иванов Иван Иванович', 'client', '+7 900 111 22 33'),
        ('test_master', 'Test12345!', 'Петров Пётр Петрович', 'master', '+7 900 444 55 66'),
        ('admin', 'Admin12345!', 'Администратор Системы', 'admin', '+7 900 777 88 99'),
    ]
    test_objs = []
    for username, password, fullname, role, phone in test_users:
        u = User(username=username, full_name=fullname, role=role)
        u.set_password(password)
        u.phone = encrypt(phone)
        db.session.add(u)
        test_objs.append(u)

    db.session.commit()
    all_clients = clients + [u for u in test_objs if u.role == 'client']
    all_masters = masters + [u for u in test_objs if u.role == 'master']
    all_admins = admins + [u for u in test_objs if u.role == 'admin']
    all_users = all_clients + all_masters + all_admins
    print(f"[✓] Создано пользователей: {len(all_clients)} клиентов, {len(all_masters)} мастеров, {len(all_admins)} админов")

    # === ЗАЯВКИ (5000) ===
    statuses = ['new', 'in_progress', 'completed', 'cancelled']
    status_weights = [0.25, 0.20, 0.45, 0.10]  # больше completed
    base_date = datetime(2025, 6, 1)
    requests_list = []
    for i in range(5000):
        client = random.choice(all_clients)
        service = random.choice(services)
        status = random.choices(statuses, weights=status_weights, k=1)[0]
        created = base_date + timedelta(days=random.randint(0, 180), hours=random.randint(0,23), minutes=random.randint(0,59))
        completed = created + timedelta(hours=random.randint(1, 48)) if status == 'completed' else None

        r = Request(
            user_id=client.id,
            service_id=service.id,
            status=status,
            master_id=random.choice(all_masters).id if status in ('in_progress', 'completed') else None,
            created_at=created,
            completed_at=completed
        )
        r.address = encrypt(fake.address())
        r.document_proof = encrypt(f"Паспорт {random.randint(1000,9999)} {random.randint(100000,999999)}")
        db.session.add(r)
        requests_list.append(r)

        # Каждые 500 заявок — коммит, чтобы не забить память
        if (i + 1) % 500 == 0:
            db.session.commit()
            print(f"  ... заявок: {i+1}/5000")

    db.session.commit()
    print(f"[✓] Создано {len(requests_list)} заявок (5000)")

    # === SECURITY_LOGS (~8000 записей) ===
    log_actions = ['failed_login', 'successful_login', 'request_created', 'request_completed',
                   'password_reset_by_admin', 'user_deleted', 'data_anonymized', 'unauthorized_access_attempt']
    log_weights = [0.20, 0.30, 0.20, 0.10, 0.05, 0.05, 0.05, 0.05]

    logs = []
    for i in range(8000):
        user = random.choice(all_users)
        action = random.choices(log_actions, weights=log_weights, k=1)[0]
        ts = base_date + timedelta(days=random.randint(0, 180), hours=random.randint(0,23), minutes=random.randint(0,59))
        ip = f"192.168.{random.randint(1,255)}.{random.randint(1,255)}"
        if action == 'failed_login':
            ip = f"45.{random.randint(10,99)}.{random.randint(100,200)}.{random.randint(1,255)}"  # внешние IP для атак

        log = SecurityLog(
            user_id=user.id,
            action=action,
            ip_address=ip,
            timestamp=ts
        )
        db.session.add(log)
        logs.append(log)

        if (i + 1) % 1000 == 0:
            db.session.commit()
            print(f"  ... логов: {i+1}/8000")

    db.session.commit()
    print(f"[✓] Создано {len(logs)} записей security_logs")

    print("\n" + "="*50)
    print("[✓] СИД ЗАВЕРШЁН УСПЕШНО!")
    print("="*50)
    print(f"    Пользователей: {len(all_users)} (клиентов: {len(all_clients)}, мастеров: {len(all_masters)}, админов: {len(all_admins)})")
    print(f"    Заявок:        {len(requests_list)}")
    print(f"    Логов ИБ:      {len(logs)}")
    print(f"\nТестовые аккаунты:")
    print(f"    Клиент:  test_client  / Test12345!")
    print(f"    Мастер:  test_master  / Test12345!")
    print(f"    Админ:   admin        / Admin12345!")