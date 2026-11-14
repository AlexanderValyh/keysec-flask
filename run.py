from app import create_app
from app.extensions import db

app = create_app()

if __name__ == '__main__':
    # Создаем таблицы в БД при первом запуске (потом можно убрать)
    with app.app_context():
        db.create_all()
        
    app.run(debug=True, host='0.0.0.0', port=5000)