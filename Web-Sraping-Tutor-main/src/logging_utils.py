import logging
from pathlib import Path

from .config import LOGS_DIR


def setup_logging(level: int = logging.INFO) -> None:
    """Configure logging to console + file."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file: Path = LOGS_DIR / "scraper.log"

    # reset default handlers to avoid duplicate logs if re-run
    for h in logging.root.handlers[:]:
        logging.root.removeHandler(h)

    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(log_file, encoding="utf-8"),
        ],
    )
