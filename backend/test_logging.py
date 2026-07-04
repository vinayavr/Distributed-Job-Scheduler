from app.core.logging import configure_logging, get_logger

configure_logging()

logger = get_logger(__name__)

logger.debug("Debug message")

logger.info("Information message")

logger.warning("Warning message")

logger.error("Error message")

logger.critical("Critical message")