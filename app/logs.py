import json
import logging
import os
import sys
from datetime import datetime, timezone

STUDENT_ID = os.getenv("STUDENT_ID", "20222022607,20222022633")


class JsonFormatter(logging.Formatter):
    """Writes every log record as one JSON line so Loki can parse it."""

    def format(self, record):
        data = {
            "time": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "message": record.getMessage(),
            "student_id": STUDENT_ID,
        }
        return json.dumps(data)


def get_logger():
    logger = logging.getLogger("todo-app")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger
