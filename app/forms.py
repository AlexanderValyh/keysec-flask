from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Length, EqualTo, Regexp


class RegisterForm(FlaskForm):
    username = StringField('Логин', validators=[
        DataRequired(message='Логин обязателен'),
        Length(min=3, max=50, message='Логин от 3 до 50 символов')
    ])
    full_name = StringField('ФИО', validators=[
        DataRequired(message='ФИО обязательно'),
        Length(min=5, max=100, message='ФИО от 5 до 100 символов')
    ])
    phone = StringField('Телефон', validators=[
        DataRequired(message='Телефон обязателен'),
        # 🔧 РАСШИРЕННЫЙ лимит: до 25 символов, чтобы принимать
        # форматы: +79001234567, +7 (900) 123-45-67, 8-900-123-45-67
        Regexp(
            r'^\+?[0-9\s\-()]{10,25}$',
            message='Некорректный формат телефона (пример: +79001234567)'
        )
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
        Length(min=10, max=500, message='Адрес от 10 до 500 символов')
    ])
    document_proof = TextAreaField('Данные документа о собственности', validators=[
        Length(max=500, message='Максимум 500 символов')
    ])
    submit = SubmitField('Создать защищенную заявку')