"""Small MySQL connection factory."""
import mysql.connector
from app.config import settings

def get_db_connection():
    if not settings.db_user:
        raise RuntimeError("DB_USER is not configured. Set database variables in .env.")
    return mysql.connector.connect(host=settings.db_host, port=settings.db_port,
        user=settings.db_user, password=settings.db_password, database=settings.db_name,
        connection_timeout=5, charset="utf8mb4", use_unicode=True)
