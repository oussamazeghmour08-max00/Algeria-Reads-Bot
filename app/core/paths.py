from __future__ import annotations

import os
import tempfile
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
BACKUPS_DIR = BASE_DIR / "backups"
TEMP_DIR = BASE_DIR / "tmp"
DATABASE_PATH = DATA_DIR / "algeria_reads.db"


def ensure_runtime_directories() -> None:
    """Create all writable project directories in a cross-platform way."""
    for directory in (DATA_DIR, LOGS_DIR, BACKUPS_DIR, TEMP_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def safe_temp_file(prefix: str = "algeria_reads_", suffix: str = "") -> Path:
    """Reserve a temporary path without assuming /tmp or Windows-specific paths."""
    ensure_runtime_directories()
    try:
        handle, name = tempfile.mkstemp(prefix=prefix, suffix=suffix, dir=TEMP_DIR)
    except OSError:
        handle, name = tempfile.mkstemp(prefix=prefix, suffix=suffix)
    os.close(handle)
    return Path(name)
