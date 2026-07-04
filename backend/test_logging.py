from app.core.logging import configure_logging, get_logger

configure_logging()

logger = get_logger(__name__)

logger.info("Application started")

logger.warning("Warning test")

logger.error("Error test")