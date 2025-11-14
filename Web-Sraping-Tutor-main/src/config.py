import os
from pathlib import Path

# Base Jira URL
JIRA_BASE_URL = "https://jira.atlassian.com/rest/api/2"

# Default projects for demo
DEFAULT_PROJECTS = ["JRASERVER"]

# Pagination & HTTP config
PAGE_SIZE = int(os.getenv("MAX_RESULTS_PER_PAGE", "50"))
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "15"))

# Paths
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
LOGS_DIR = ROOT_DIR / "logs"
STATE_PATH = ROOT_DIR / "state.json"


def ensure_directories() -> None:
    for d in [DATA_DIR, RAW_DIR, PROCESSED_DIR, LOGS_DIR]:
        d.mkdir(parents=True, exist_ok=True)
