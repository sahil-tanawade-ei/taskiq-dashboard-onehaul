import sys

from loguru import logger

logger.remove()

logger.add(
    sys.stdout,
    colorize=True,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
           "<level>{level: <8}</level> | "
           "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
           "<level>{message}</level>",
    level="DEBUG"
)

# Optionally add a rotating file logger
logger.add("logs/app.log", rotation="1 MB", retention="7 days", compression="zip")
