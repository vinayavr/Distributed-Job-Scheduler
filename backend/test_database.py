from app.database.health import check_database_connection

if check_database_connection():
    print("Database Connected Successfully")