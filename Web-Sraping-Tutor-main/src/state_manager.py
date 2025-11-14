import json
import logging
from typing import Dict, Any

from .config import STATE_PATH

logger = logging.getLogger(__name__)


def load_state() -> Dict[str, Any]:
    """Load state from disk, or return empty dict if missing/corrupt."""
    if not STATE_PATH.exists():
        return {}
    try:
        with STATE_PATH.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        logger.warning("State file %s is corrupted, starting with empty state", STATE_PATH)
        return {}


def save_state(state: Dict[str, Any]) -> None:
    tmp = STATE_PATH.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    tmp.replace(STATE_PATH)


def get_last_offset(project_key: str, state: Dict[str, Any]) -> int:
    return int(state.get(project_key, {}).get("last_start_at", 0))


def update_offset(project_key: str, new_offset: int, state: Dict[str, Any]) -> None:
    if project_key not in state:
        state[project_key] = {}
    state[project_key]["last_start_at"] = int(new_offset)
    save_state(state)
    logger.debug("Updated state for %s to %d", project_key, new_offset)
