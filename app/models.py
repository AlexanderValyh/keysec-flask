from datetime import datetime
from flask_login import UserMixin
from cryptography.fernet import Fernet
import os
from app.extensions import db, bcrypt


# Загружаем ключ шифрования из .env
def get_fernet():
    key = os.getenv('ENCRYPTION_KEY')
    if not key:
        raise ValueError("ENCRYPTION_KEY не найден в .env файле!")
    return Fernet(key.encode())


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(20), nullable=False, default='client')
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    password_reset_required = db.Column(db.Boolean, default=False)  # 🔑 НОВОЕ ПОЛЕ
    # ✅ Явно указываем foreign_keys для каждого relationship
    # Клиентские заявки (user_id)
    requests = db.relationship(
        'Request',
        foreign_keys='[Request.user_id]',
        backref='user',
        lazy=True
    )

    # Мастерские заявки (master_id)
    master_requests = db.relationship(
        'Request',
        foreign_keys='[Request.master_id]',
        backref='master',
        lazy=True
    )

    def set_password(self, password):
        """🔐 Хеширование пароля с солью через Bcrypt (Этап 3.1 методички)"""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        """Проверка пароля через Bcrypt"""
        return bcrypt.check_password_hash(self.password_hash, password)

    def set_phone(self, phone_plain):
        """Шифрование телефона (Fernet)"""
        if phone_plain:
            f = get_fernet()
            self.phone = f.encrypt(phone_plain.encode()).decode()
        else:
            self.phone = None

    def get_phone(self):
        """Расшифровка телефона"""
        if self.phone:
            f = get_fernet()
            return f.decrypt(self.phone.encode()).decode()
        return None

    def __repr__(self):
        return f'<User {self.username}>'


class Service(db.Model):
    __tablename__ = 'services'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)

    requests = db.relationship('Request', backref='service', lazy=True)

    def __repr__(self):
        return f'<Service {self.title}>'


class Request(db.Model):
    __tablename__ = 'requests'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    master_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'), nullable=False)
    status = db.Column(db.String(20), default='new')
    address = db.Column(db.Text, nullable=True)
    document_proof = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)

    def set_secure_data(self, address_plain, doc_plain=None):
        """Шифрование адреса и документов (Fernet)"""
        f = get_fernet()
        if address_plain:
            self.address = f.encrypt(address_plain.encode()).decode()
        if doc_plain:
            self.document_proof = f.encrypt(doc_plain.encode()).decode()

    def get_address(self):
        if self.address:
            f = get_fernet()
            return f.decrypt(self.address.encode()).decode()
        return None

    def get_document(self):
        if self.document_proof:
            f = get_fernet()
            return f.decrypt(self.document_proof.encode()).decode()
        return None

    def anonymize(self):
        """Механизм «Забвения»: замена ПДн на анонимную зашифрованную строку"""
        f = get_fernet()
        self.address = f.encrypt("[АДРЕС УДАЛЕН ПО ИСТЕЧЕНИИ СРОКА]".encode()).decode()
        self.document_proof = f.encrypt("[ДОКУМЕНТ УДАЛЕН]".encode()).decode()

    def hard_delete(self):
        """Полное удаление ПДн (NULL в БД)
        
        ВАЖНО: Для работы этого метода необходимо снять ограничение NOT NULL 
        с полей address и document_proof в таблице requests.
        
        Выполнить в pgAdmin:
        ALTER TABLE requests ALTER COLUMN address DROP NOT NULL;
        ALTER TABLE requests ALTER COLUMN document_proof DROP NOT NULL;
        """
        self.address = None
        self.document_proof = None

    def __repr__(self):
        return f'<Request {self.id}>'


class SecurityLog(db.Model):
    __tablename__ = 'security_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=True)
    action = db.Column(db.String(100), nullable=False)
    ip_address = db.Column(db.String(45), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<SecurityLog {self.action} at {self.timestamp}>'