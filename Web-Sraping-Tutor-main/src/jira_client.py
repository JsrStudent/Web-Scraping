import logging
import time
from typing import Any, Dict, Optional

import requests

from .config import JIRA_BASE_URL, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)


class JiraError(Exception):
    """Custom exception for Jira-related errors."""


class JiraClient:
    """Simple Jira REST client with retry and backoff."""

    def __init__(
        self,
        base_url: str = JIRA_BASE_URL,
        timeout: int = REQUEST_TIMEOUT,
        max_retries: int = 5,
        backoff_factor: float = 2.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.session = requests.Session()

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        attempt = 0

        while True:
            attempt += 1
            try:
                resp = self.session.request(
                    method=method,
                    url=url,
                    params=params,
                    timeout=self.timeout,
                )
            except requests.RequestException as exc:
                if attempt > self.max_retries:
                    logger.error("Network error on %s after %d attempts: %s", url, attempt, exc)
                    raise
                sleep_for = self.backoff_factor ** (attempt - 1)
                logger.warning(
                    "Network error on %s (attempt %d/%d). Retrying in %.1fs...",
                    url,
                    attempt,
                    self.max_retries,
                    sleep_for,
                )
                time.sleep(sleep_for)
                continue

            if resp.status_code == 429:
                # rate limit
                if attempt > self.max_retries:
                    logger.error("Rate limit on %s after %d attempts", url, attempt)
                    resp.raise_for_status()
                retry_after = resp.headers.get("Retry-After")
                try:
                    sleep_for = float(retry_after) if retry_after else self.backoff_factor ** (attempt - 1)
                except ValueError:
                    sleep_for = self.backoff_factor ** (attempt - 1)
                logger.warning(
                    "Rate limited on %s (attempt %d/%d). Retrying in %.1fs...",
                    url,
                    attempt,
                    self.max_retries,
                    sleep_for,
                )
                time.sleep(sleep_for)
                continue

            if 500 <= resp.status_code < 600:
                if attempt > self.max_retries:
                    logger.error("Server error %s on %s after %d attempts", resp.status_code, url, attempt)
                    resp.raise_for_status()
                sleep_for = self.backoff_factor ** (attempt - 1)
                logger.warning(
                    "Server error %s on %s (attempt %d/%d). Retrying in %.1fs...",
                    resp.status_code,
                    url,
                    attempt,
                    self.max_retries,
                    sleep_for,
                )
                time.sleep(sleep_for)
                continue

            if not resp.ok:
                logger.error("Non-retryable HTTP error %s on %s", resp.status_code, url)
                resp.raise_for_status()

            return resp.json()

    def search_issues(
        self,
        project_key: str,
        start_at: int = 0,
        max_results: int = 50,
    ) -> Dict[str, Any]:
        jql = f"project={project_key} ORDER BY created ASC"
        params: Dict[str, Any] = {
            "jql": jql,
            "startAt": start_at,
            "maxResults": max_results,
            "fields": ",".join(
                [
                    "summary",
                    "description",
                    "issuetype",
                    "status",
                    "priority",
                    "assignee",
                    "reporter",
                    "labels",
                    "created",
                    "updated",
                    "comment",
                    "project",
                ]
            ),
            "expand": "renderedFields,comment",
        }
        return self._request("GET", "/search", params=params)
