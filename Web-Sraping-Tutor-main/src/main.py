import argparse

from .config import DEFAULT_PROJECTS, PAGE_SIZE, ensure_directories
from .logging_utils import setup_logging
from .jira_client import JiraClient
from .scraper import scrape_project


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Apache Jira scraper – build JSONL dataset for LLM training"
    )
    parser.add_argument(
        "--projects",
        type=str,
        default=",".join(DEFAULT_PROJECTS),
        help="Comma-separated Jira project keys (default: KAFKA,HADOOP,SPARK)",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        default=PAGE_SIZE,
        help=f"Number of issues per API page (default: {PAGE_SIZE})",
    )
    parser.add_argument(
        "--max-issues-per-project",
        type=int,
        default=None,
        help="Maximum issues to scrape per project (default: no limit)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    ensure_directories()
    setup_logging()

    projects = [p.strip() for p in args.projects.split(",") if p.strip()]

    client = JiraClient()

    for project_key in projects:
        scrape_project(
            project_key=project_key,
            client=client,
            page_size=args.page_size,
            max_issues=args.max_issues_per_project,
        )


if __name__ == "__main__":
    main()
