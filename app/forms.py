from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Length, EqualTo, ValidationError
import re


def validate_phone_format(form, field):
    """Валидатор для формата телефона: +7 XXX XXX XX XX или 8 XXX XXX XX XX"""
    phone = field.data.strip()

    # Считаем ТОЛЬКО цифры (удаляем всё не-цифровое, включая +)
    digits_only = re.sub(r'\D', '', phone)

    if len(digits_only) != 11:
        raise ValidationError('Телефон должен содержать 11 цифр')

    # Допускаем два формата: с +7 и с 8
    pattern_plus = r'^\+7\s\d{3}\s\d{3}\s\d{2}\s\d{2}$'
    pattern_eight = r'^8\s\d{3}\s\d{3}\s\d{2}\s\d{2}$'

    if not (re.match(pattern_plus, phone) or re.match(pattern_eight, phone)):
        raise ValidationError('Неверный формат. Пример: +7 900 111 22 33')


def validate_full_name_format(form, field):
    """Проверка формата ФИО: Иванов Иван Иванович"""
    parts = field.data.strip().split()

    if len(parts) < 2 or len(parts) > 3:
        raise ValidationError('ФИО должно содержать 2 или 3 слова (Фамилия Имя [Отчество])')

    for part in parts:
        if not re.match(r'^[А-Яа-яЁё]+$', part):
            raise ValidationError('ФИО должно содержать только русские буквы')
        if len(part) < 2:
            raise ValidationError('Каждое слово в ФИО должно быть минимум 2 символа')
        if not part[0].isupper():
            raise ValidationError('Каждое слово в ФИО должно начинаться с заглавной буквы')


def validate_address_format(form, field):
    """Проверка формата адреса"""
    address = field.data.strip()

    if len(address) < 10:
        raise ValidationError('Адрес слишком короткий. Укажите город, улицу и дом')

    has_city = any(word in address.lower() for word in ['г.', 'город', 'пос.', 'поселок', 'дер.', 'деревня', 'с.', 'село'])
    has_street = any(word in address.lower() for word in ['ул.', 'улица', 'пр.', 'проспект', 'пер.', 'переулок', 'бул.', 'бульвар', 'наб.', 'набережная'])
    has_number = any(char.isdigit() for char in address)

    if not (has_city and has_street and has_number):
        raise ValidationError('Адрес должен содержать город, улицу и номер дома (пример: г. Курск, ул. Ленина, д. 10)')


class RegisterForm(FlaskForm):
    username = StringField('Логин', validators=[
        DataRequired(message='Логин обязателен'),
        Length(min=3, max=50, message='Логин от 3 до 50 символов')
    ])

    full_name = StringField('ФИО', validators=[
        DataRequired(message='ФИО обязательно'),
        Length(min=5, max=100, message='ФИО от 5 до 100 символов'),
        validate_full_name_format
    ])

    phone = StringField('Телефон', validators=[
        DataRequired(message='Телефон обязателен'),
        validate_phone_format
    ])

    password = PasswordField('Пароль', validators=[
        DataRequired(message='Пароль обязателен'),
        Length(min=8, message='Пароль минимум 8 символов')
    ])

    password2 = PasswordField('Повторите пароль', validators=[
        DataRequired(message='Повторите пароль'),
        EqualTo('password', message='Пароли не совпадают')
    ])

    submit = SubmitField('Зарегистрироваться')


class LoginForm(FlaskForm):
    username = StringField('Логин', validators=[DataRequired(message='Введите логин')])
    password = PasswordField('Пароль', validators=[DataRequired(message='Введите пароль')])
    submit = SubmitField('Войти')


class RequestForm(FlaskForm):
    service_id = SelectField('Выберите услугу', coerce=int, validators=[DataRequired()])

    address = TextAreaField('Адрес вызова', validators=[
        DataRequired(message='Адрес обязателен'),
        Length(min=10, max=500, message='Адрес от 10 до 500 символов'),
        validate_address_format
    ])

    document_proof = TextAreaField('Подтверждение права собственности', validators=[
        Length(max=500, message='Максимум 500 символов')
    ])

    submit = SubmitField('Отправить защищенную заявку')