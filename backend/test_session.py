from sqlalchemy import text

from app.database.session import SessionLocal

db = SessionLocal()

print(db.execute(text("SELECT 1")).scalar())

db.close()