"""Export debate moderator final decision to <target_project>/decisions/ folder as Markdown.

After Architecture Debate or Code Review Debate, the discussion moderator's final decision
(summary) is written under the target project (e.g. target_projects/sample-webapp/decisions/).
Creates decisions dir if missing.
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from .analysis_export import _slug_from_task


def ensure_decisions_dir(base_path: Path) -> Path:
    """Ensure decisions folder exists; create if not.

    Args:
        base_path: Target project root (e.g. target_projects/sample-webapp).
                  Decisions will be created at base_path/decisions/.

    Returns:
        Path to decisions directory.
    """
    base_path = Path(base_path).resolve()
    decisions_dir = base_path / "decisions"
    decisions_dir.mkdir(parents=True, exist_ok=True)
    return decisions_dir


def write_decision_md(
    project_path: str,
    task_description: str,
    decision_type: str,
    debate_result: Dict[str, Any],
) -> Optional[Path]:
    """Write debate moderator final decision to <project_path>/decisions/<type>_<timestamp>_<slug>.md.

    Creates decisions folder under the target project if missing.
    Uses debate_result["summary"] as the moderator's final decision content.

    Args:
        project_path: Target project root (e.g. target_projects/sample-webapp).
        task_description: Original task text.
        decision_type: "architecture" or "code_review".
        debate_result: Stage output with "summary" (moderator final decision), optionally "success".

    Returns:
        Path to written file, or None if skipped (no summary) or write error.
    """
    summary = (debate_result or {}).get("summary")
    if not summary:
        return None
    if isinstance(summary, dict):
        summary = str(summary)
    base = Path(project_path).resolve()
    decisions_dir = ensure_decisions_dir(base)
    now = datetime.now(timezone.utc)
    ts = now.strftime("%Y-%m-%d_%H-%M-%S")
    slug = _slug_from_task(task_description)
    name = f"{decision_type}_{ts}_{slug}.md"
    out = decisions_dir / name
    title = "Architecture debate – final decision" if decision_type == "architecture" else "Code review debate – final decision"
    parts = [
        f"# {title}",
        "",
        f"- **Task:** " + (task_description.strip()[:500] + ("…" if len(task_description.strip()) > 500 else "")),
        f"- **Project:** {base.name}",
        f"- **At:** {now.isoformat()}",
        "",
        "---",
        "",
        "## Moderator final decision",
        "",
        str(summary).strip(),
        "",
    ]
    try:
        out.write_text("\n".join(parts), encoding="utf-8")
        return out
    except Exception:
        return None
