import sys
import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Подключаемся к БД
conn = psycopg2.connect(
    host=os.getenv('DB_HOST', 'localhost'),
    port=os.getenv('DB_PORT', '5433'),
    database=os.getenv('DB_NAME', 'keyservice_db'),
    user=os.getenv('DB_USER', 'postgres'),
    password=os.getenv('DB_PASSWORD', 'postgres123')
)

# Запрос: берем только аналитические данные (БЕЗ address и document_proof!)
query = """
    SELECT 
        r.id,
        r.status,
        s.title as service_name,
        s.price,
        r.created_at,
        r.completed_at
    FROM requests r
    LEFT JOIN services s ON r.service_id = s.id
    ORDER BY r.created_at DESC
"""

print("🔄 Выгружаем данные из PostgreSQL...")
df = pd.read_sql_query(query, conn)
conn.close()

# Сохраняем в CSV
csv_path = os.path.join(os.path.dirname(__file__), 'datalens_dataset.csv')
df.to_csv(csv_path, index=False, encoding='utf-8-sig')
print(f"✅ Готово! Файл сохранен: {csv_path}")
print(f"📊 Всего строк для аналитики: {len(df)}")