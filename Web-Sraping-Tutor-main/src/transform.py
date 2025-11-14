from typing import Any, Dict, List, Optional


def _clean_text(text: Optional[str]) -> str:
    if text is None:
        return ""
    return text.replace("\r\n", "\n").replace("\r", "\n").strip()


def transform_issue(raw_issue: Dict[str, Any]) -> Dict[str, Any]:
    issue_id = raw_issue.get("id")
    issue_key = raw_issue.get("key")
    fields: Dict[str, Any] = raw_issue.get("fields", {})

    summary = _clean_text(fields.get("summary"))
    description = _clean_text(fields.get("description"))

    status = (fields.get("status") or {}).get("name")
    priority = (fields.get("priority") or {}).get("name")
    issue_type = (fields.get("issuetype") or {}).get("name")
    labels: List[str] = fields.get("labels") or []

    reporter = (fields.get("reporter") or {}).get("displayName")
    assignee = (fields.get("assignee") or {}).get("displayName")

    created_at = fields.get("created")
    updated_at = fields.get("updated")
    resolved_at = fields.get("resolutiondate")

    project_key = (fields.get("project") or {}).get("key")

    comments_block = fields.get("comment") or {}
    raw_comments: List[Dict[str, Any]] = comments_block.get("comments", [])

    comments: List[Dict[str, Any]] = []
    for c in raw_comments:
        author = (c.get("author") or {}).get("displayName")
        created = c.get("created")
        body = _clean_text(c.get("body"))
        if not body:
            continue
        comments.append(
            {
                "author": author,
                "created_at": created,
                "body": body,
            }
        )

    discussion_parts: List[str] = []
    if description:
        discussion_parts.append("Description:\n" + description)
    if comments:
        joined = "\n\n".join(
            f"{c['author'] or 'Unknown'} ({c['created_at']}):\n{c['body']}" for c in comments
        )
        discussion_parts.append("Comments:\n" + joined)
    full_discussion = "\n\n".join(discussion_parts).strip()

    derived_tasks = {
        "summary_task": {
            "instruction": "Summarize this Jira issue in one sentence.",
            "input": full_discussion or description or summary,
            "target": summary,
        },
        "classification_task": {
            "instruction": "Classify this issue into a type such as Bug, Task, Improvement, etc.",
            "input": description or summary,
            "target": issue_type,
        },
        "priority_task": {
            "instruction": "Classify the Jira issue into a priority such as Blocker, Critical, Major, Minor, Trivial.",
            "input": description or summary,
            "target": priority,
        },
    }

    return {
        "id": issue_id,
        "key": issue_key,
        "project": project_key,
        "summary": summary,
        "description": description,
        "status": status,
        "priority": priority,
        "issue_type": issue_type,
        "labels": labels,
        "reporter": reporter,
        "assignee": assignee,
        "created_at": created_at,
        "updated_at": updated_at,
        "resolved_at": resolved_at,
        "comments": comments,
        "raw": {"url_suffix": f"/browse/{issue_key}" if issue_key else None},
        "derived_tasks": derived_tasks,
    }
