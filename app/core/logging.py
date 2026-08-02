from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from app.core.paths import LOGS_DIR, ensure_runtime_directories


LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def configure_logging(level: int = logging.INFO) -> None:
    """Configure console and rotating file logs on Windows, Linux and macOS."""
    ensure_runtime_directories()

    root = logging.getLogger()
    root.setLevel(level)

    # Avoid duplicate handlers when run_bot is restarted in tests.
    if getattr(root, "_algeria_reads_configured", False):
        return

    formatter = logging.Formatter(LOG_FORMAT)

    console = logging.StreamHandler()
    console.setLevel(level)
    console.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        LOGS_DIR / "bot.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    error_handler = RotatingFileHandler(
        LOGS_DIR / "errors.log",
        maxBytes=2 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)

    root.addHandler(console)
    root.addHandler(file_handler)
    root.addHandler(error_handler)
    root._algeria_reads_configured = True  # type: ignore[attr-defined]
