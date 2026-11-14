import sys
import os
import random
from datetime import datetime, timedelta

# Добавляем корень проекта в путь, чтобы импортировать app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from app.models import User, Service, Request
from faker import Faker

# Инициализируем Faker с русской локализацией
fake = Faker('ru_RU')
app = create_app()

def seed_database():
    with app.app_context():
        print("🔄 Начинаем наполнение базы данных...")
        
        # 1. Создаем услуги, если их нет
        if Service.query.count() == 0:
            services_data = [
                {"title": "Вскрытие замка 1-й категории (навесной)", "price": 1500.00},
                {"title": "Вскрытие замка 2-й категории (сувальдный)", "price": 2500.00},
                {"title": "Вскрытие замка 3-й категории (цилиндровый)", "price": 3500.00},
                {"title": "Изготовление дубликата ключа", "price": 500.00},
                {"title": "Замена личинки замка", "price": 2000.00}
            ]
            for s in services_data:
                db.session.add(Service(**s))
            db.session.commit()
            print("✅ Услуги добавлены.")

        services = Service.query.all()

        # 2. Создаем мастеров (5 человек)
        masters = []
        for _ in range(5):
            master = User(
                role='master',
                username=f"master_{fake.user_name()}",
                full_name=fake.name(),
                phone=fake.phone_number()
            )
            master.set_password("master123")
            master.set_phone(master.phone) # Шифруем
            db.session.add(master)
            masters.append(master)
        db.session.commit()
        print("✅ Мастера добавлены.")

        # 3. Создаем клиентов (20 человек)
        clients = []
        for _ in range(20):
            client = User(
                role='client',
                username=f"client_{fake.user_name()}",
                full_name=fake.name(),
                phone=fake.phone_number()
            )
            client.set_password("client123")
            client.set_phone(client.phone) # Шифруем
            db.session.add(client)
            clients.append(client)
        db.session.commit()
        print("✅ Клиенты добавлены.")

        # 4. Генерируем 5000+ заявок
        print("🔄 Генерация 5000 заявок (это займет ~10-15 секунд)...")
        requests_to_add = []
        
        for i in range(5000):
            # Случайная дата за последние 6 месяцев
            days_ago = random.randint(0, 180)
            created_at = datetime.now() - timedelta(days=days_ago)
            
            # Случайный статус с весами (больше выполненных, меньше новых)
            status = random.choices(
                ['new', 'in_progress', 'completed', 'cancelled'], 
                weights=[10, 20, 60, 10]
            )[0]
            
            completed_at = None
            if status == 'completed':
                completed_at = created_at + timedelta(hours=random.randint(1, 5))

            req = Request(
                user_id=random.choice(clients).id,
                master_id=random.choice(masters).id if status != 'new' else None,
                service_id=random.choice(services).id,
                status=status,
                created_at=created_at,
                completed_at=completed_at
            )
            
            # 🔒 Шифруем конфиденциальные данные "на лету"
            fake_address = f"г. {fake.city()}, {fake.street_name()}, д. {fake.building_number()}, кв. {fake.building_number()}"
            fake_doc = f"Паспорт: {fake.random_number(digits=4)} {fake.random_number(digits=6)}" if random.random() > 0.3 else None
            
            req.set_secure_data(fake_address, fake_doc)
            requests_to_add.append(req)

            # Пакетная вставка по 500 записей для скорости
            if len(requests_to_add) >= 500:
                db.session.add_all(requests_to_add)
                db.session.commit()
                print(f"   ↳ Сохранено {i + 1} из 5000 заявок...")
                requests_to_add = []

        # Сохраняем остаток
        if requests_to_add:
            db.session.add_all(requests_to_add)
            db.session.commit()

        print("🎉 ГОТОВО! База данных успешно наполнена 5000+ записями.")
        print("💡 Подсказка: Теперь ты можешь выгрузить эти данные в Yandex DataLens для дашборда.")

if __name__ == '__main__':
    seed_database()