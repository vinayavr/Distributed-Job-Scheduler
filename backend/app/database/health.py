from sqlalchemy import text

from app.database.session import SessionLocal


def check_database_connection() -> bool:
    with SessionLocal() as session:
        session.execute(text("SELECT 1"))
    return True