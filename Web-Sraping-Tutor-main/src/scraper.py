import json
import logging
from pathlib import Path
from typing import Optional

from .jira_client import JiraClient
from .transform import transform_issue
from .config import PROCESSED_DIR
from . import state_manager

logger = logging.getLogger(__name__)


def scrape_project(
    project_key: str,
    client: JiraClient,
    page_size: int = 50,
    max_issues: Optional[int] = None,
    output_path: Optional[Path] = None,
) -> None:
    if output_path is None:
        output_path = PROCESSED_DIR / f"{project_key.lower()}_issues.jsonl"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    state = state_manager.load_state()
    start_at = state_manager.get_last_offset(project_key, state)
    total_written = 0

    logger.info("Starting scrape for project=%s from startAt=%d", project_key, start_at)

    while True:
        if max_issues is not None and total_written >= max_issues:
            logger.info("Reached max_issues=%d for %s", max_issues, project_key)
            break

        if max_issues is not None:
            remaining = max_issues - total_written
            page_size_this = min(page_size, remaining)
        else:
            page_size_this = page_size

        page = client.search_issues(
            project_key=project_key,
            start_at=start_at,
            max_results=page_size_this,
        )
        issues = page.get("issues", [])
        if not issues:
            logger.info("No more issues for project=%s", project_key)
            break

        with output_path.open("a", encoding="utf-8") as f:
            for raw_issue in issues:
                try:
                    cleaned = transform_issue(raw_issue)
                except Exception as exc:  # noqa: BLE001
                    logger.exception("Error transforming issue %s: %s", raw_issue.get("key"), exc)
                    continue
                f.write(json.dumps(cleaned, ensure_ascii=False) + "\n")
                total_written += 1

        start_at += len(issues)
        state_manager.update_offset(project_key, start_at, state)
        logger.info(
            "Project=%s: written=%d, next startAt=%d",
            project_key,
            total_written,
            start_at,
        )

    logger.info("Finished project=%s. Total written=%d", project_key, total_written)
