import os
from dotenv import load_dotenv
from flask_login import UserMixin
from cryptography.fernet import Fernet

from app.extensions import db, bcrypt

# Загружаем переменные окружения из файла .env
load_dotenv()

# Инициализация шифровальщика Fernet
# Убедитесь, что ENCRYPTION_KEY прописан в вашем .env файле!
encryption_key = os.getenv('ENCRYPTION_KEY')
if not encryption_key:
    raise ValueError("Ошибка: Ключ ENCRYPTION_KEY не найден в файле .env")

fernet = Fernet(encryption_key.encode())


class User(UserMixin, db.Model):
    """Модель пользователя (Клиент, Мастер, Администратор)"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(20), nullable=False, default='client')
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.Text, nullable=False)  # Шифруется
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    # --- Методы для пароля (Хеширование Bcrypt) ---
    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        
    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    # --- Методы для телефона (Шифрование Fernet) ---
    def set_phone(self, phone_plain):
        self.phone = fernet.encrypt(phone_plain.encode('utf-8')).decode('utf-8')
        
    def get_phone(self):
        return fernet.decrypt(self.phone.encode('utf-8')).decode('utf-8')


class Service(db.Model):
    """Справочник услуг"""
    __tablename__ = 'services'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10, 2), nullable=False)


class Request(db.Model):
    """Модель заявки на услугу (Вскрытие замков / Изготовление ключей)"""
    __tablename__ = 'requests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    master_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'), nullable=False)
    
    address = db.Column(db.Text, nullable=False)          # Шифруется
    document_proof = db.Column(db.Text, nullable=True)    # Шифруется
    
    status = db.Column(db.String(30), default='new')
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    completed_at = db.Column(db.DateTime, nullable=True)

    # --- Методы для конфиденциальных данных ---
    def set_secure_data(self, address_plain, doc_plain=None):
        """Шифрует адрес и документ перед сохранением в БД"""
        self.address = fernet.encrypt(address_plain.encode('utf-8')).decode('utf-8')
        if doc_plain:
            self.document_proof = fernet.encrypt(doc_plain.encode('utf-8')).decode('utf-8')

    def get_secure_data(self):
        """Дешифрует данные при чтении из БД"""
        return {
            'address': fernet.decrypt(self.address.encode('utf-8')).decode('utf-8'),
            'document_proof': fernet.decrypt(self.document_proof.encode('utf-8')).decode('utf-8') if self.document_proof else None
        }

    def anonymize(self):
        """Механизм 'Забвения': анонимизирует данные после выполнения заявки"""
        # ИСПРАВЛЕНИЕ: используем .encode('utf-8') вместо префикса b""
        self.address = fernet.encrypt("[АДРЕС УДАЛЕН ПО ИСТЕЧЕНИИ СРОКА]".encode('utf-8')).decode('utf-8')
        self.document_proof = None


class SecurityLog(db.Model):
    """Журнал аудита безопасности"""
    __tablename__ = 'security_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    ip_address = db.Column(db.String(45), nullable=False)
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())