import logging
import re

import sqlparse
from loguru import logger

RESET = "\033[0m"
CYAN = "\033[36m"
YELLOW = "\033[33m"
MAGENTA = "\033[35m"
BLUE = "\033[34m"
BOLD = "\033[1m"
DIM = "\033[2m"
SEPARATOR = f"{DIM}{'-' * 80}{RESET}"  # light gray separator line


class InterceptHandler(logging.Handler):
    def emit(self, record):
        msg = record.getMessage().strip()

        # --- SQL queries ---
        if msg.startswith(("SELECT", "UPDATE", "INSERT", "DELETE")):
            sql = sqlparse.format(msg, reindent=True, keyword_case="upper")
            msg = (
                f"\n{SEPARATOR}\n"
                f"{BOLD}{CYAN}SQL QUERY:{RESET}\n\n"
                f"{MAGENTA}{sql}{RESET}\n"
                f"{SEPARATOR}"
            )

        # --- execution time + params ---
        elif "[generated in" in msg:
            match = re.match(r"(.*\])\s*(\(.+\))", msg)
            if match:
                time_part, params = match.groups()
                msg = (
                    f"{YELLOW}Execution:{RESET} {time_part} "
                    f"{MAGENTA}Params:{RESET} {params}"
                )
            else:
                msg = f"{YELLOW}{msg}{RESET}"

        # --- transactions ---
        elif msg in ("BEGIN", "COMMIT", "ROLLBACK"):
            msg = f"{BLUE}{BOLD}{msg}{RESET}"

        # add spacing
        msg = msg + "\n"

        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        logger.opt(depth=6, exception=record.exc_info).log(level, msg)


# Apply interception globally
logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)
logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)

# Kill duplicate handlers from SQLAlchemy
for h in logging.getLogger("sqlalchemy.engine").handlers[:]:
    logging.getLogger("sqlalchemy.engine").removeHandler(h)
