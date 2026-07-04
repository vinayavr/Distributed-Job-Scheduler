from app.core.config import settings

print("=" * 50)
print("Application:", settings.APP_NAME)
print("Version:", settings.APP_VERSION)
print("Environment:", settings.ENVIRONMENT)
print("Database:", settings.DATABASE_URL[:40] + "...")
print("Log Level:", settings.LOG_LEVEL)
print("=" * 50)