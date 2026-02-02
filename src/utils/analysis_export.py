"""Export task analysis to <target_project>/analysis/ folder as Markdown.

Analysis is written under the target project (e.g. target_projects/sample-webapp/analysis/).
Ensures analysis dir exists; creates it if not. Writes one MD per run.
"""

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


def _slug_from_task(text: str, max_len: int = 40) -> str:
    """Build a safe filename slug from task description (ASCII)."""
    t = (text or "").strip()[:max_len * 2]
    t = re.sub(r"[^a-zA-Z0-9\s-]", "", t)
    t = re.sub(r"[-\s]+", "-", t).strip("-").lower()
    return (t[:max_len] or "task")[:max_len]


def ensure_analysis_dir(base_path: Path) -> Path:
    """Ensure analysis folder exists; create if not.

    Args:
        base_path: Target project root (e.g. target_projects/sample-webapp).
                  Analysis will be created at base_path/analysis/.

    Returns:
        Path to analysis directory.
    """
    base_path = Path(base_path).resolve()
    analysis_dir = base_path / "analysis"
    analysis_dir.mkdir(parents=True, exist_ok=True)
    return analysis_dir


def write_analysis_md(
    project_path: str,
    task_description: str,
    analysis_result: Dict[str, Any],
) -> Optional[Path]:
    """Write task analysis to <project_path>/analysis/<timestamp>_<slug>.md.

    Creates analysis folder under the target project if missing. Skips on missing or failed analysis.

    Args:
        project_path: Target project root (e.g. target_projects/sample-webapp).
        task_description: Original task text.
        analysis_result: Stage output with 'success', 'analysis', optionally
            'architecture_debate'.

    Returns:
        Path to written file, or None if skipped.
    """
    if not analysis_result.get("success"):
        return None
    analysis_text = analysis_result.get("analysis")
    if analysis_text is None:
        return None
    if isinstance(analysis_text, dict):
        analysis_text = str(analysis_text)
    base = Path(project_path).resolve()
    analysis_dir = ensure_analysis_dir(base)
    now = datetime.now(timezone.utc)
    ts = now.strftime("%Y-%m-%d_%H-%M-%S")
    slug = _slug_from_task(task_description)
    name = f"{ts}_{slug}.md"
    out = analysis_dir / name
    parts = [
        "# Task analysis",
        "",
        f"- **Task:** {task_description.strip()[:500]}" + ("…" if len(task_description.strip()) > 500 else ""),
        f"- **Project:** {base.name}",
        f"- **At:** {now.isoformat()}",
        "",
        "---",
        "",
        "## Analysis",
        "",
        str(analysis_text).strip(),
        "",
    ]
    debate = analysis_result.get("architecture_debate")
    if debate and isinstance(debate, dict):
        summary = debate.get("summary")
        if summary:
            parts.extend(["---", "", "## Architecture debate (summary)", "", str(summary).strip(), ""])
    try:
        out.write_text("\n".join(parts), encoding="utf-8")
        return out
    except Exception:
        return None
