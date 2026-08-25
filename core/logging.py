import json
import logging
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path


# ── JSON Formatter ────────────────────────────────────────────────────────────

class _JsonFormatter(logging.Formatter):

    def format(self, record: logging.LogRecord) -> str:
        log: dict = {
            "time":    datetime.now(timezone.utc).isoformat(),
            "level":   record.levelname,
            "logger":  record.name,
            "message": record.getMessage(),
        }

        # extra fields attached via logger.bind() / extra={}
        skip = set(logging.LogRecord.__dict__) | {
            "message", "asctime", "args", "msg",
        }
        extras = {k: v for k, v in record.__dict__.items()
                  if k not in skip and not k.startswith("_")}
        if extras:
            log.update(extras)

        if record.exc_info:
            log["exception"] = traceback.format_exception(*record.exc_info)

        return json.dumps(log, ensure_ascii=False, default=str)


# ── Setup ─────────────────────────────────────────────────────────────────────

def setup_logging(
    level: str = "INFO",
    fmt: str = "json",
    file: str | None = None,
) -> None:
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]

    if file:
        Path(file).parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(file, encoding="utf-8"))

    formatter: logging.Formatter
    if fmt == "json":
        formatter = _JsonFormatter()
    else:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
        )

    for handler in handlers:
        handler.setFormatter(formatter)

    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logging.basicConfig(level=numeric_level, handlers=handlers, force=True)

# ── Helper ─────────────────────────────────────────────────────────────

def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)