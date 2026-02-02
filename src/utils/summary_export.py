"""Export task completion summary to <target_project>/summary/ folder as Markdown.

Summary is written under the target project (e.g. target_projects/sample-webapp/summary/).
Contains: task, what was done (stages), files changed. Creates summary dir if missing.
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .analysis_export import _slug_from_task


def ensure_summary_dir(base_path: Path) -> Path:
    """Ensure summary folder exists; create if not.

    Args:
        base_path: Target project root (e.g. target_projects/sample-webapp).
                  Summary will be created at base_path/summary/.

    Returns:
        Path to summary directory.
    """
    base_path = Path(base_path).resolve()
    summary_dir = base_path / "summary"
    summary_dir.mkdir(parents=True, exist_ok=True)
    return summary_dir


def get_changed_files(project_path: str) -> List[Tuple[str, str]]:
    """Get list of changed files in the project (modified, added, untracked) via git.

    Returns:
        List of (status, file_path). status is one of: M (modified), A (added), ? (untracked), D (deleted).
        Empty list if not a git repo or on error.
    """
    project_path = Path(project_path).resolve()
    if not (project_path / ".git").exists():
        return []
    try:
        from git import Repo
        repo = Repo(str(project_path))
        result: List[Tuple[str, str]] = []
        # Working tree vs index: modified, deleted
        for item in repo.index.diff(None):
            result.append(("D", item.a_path) if item.deleted_file else ("M", item.a_path))
        # Staged vs HEAD: modified/added (not already in result)
        seen_paths = {p for _, p in result}
        for item in repo.index.diff("HEAD"):
            if item.a_path not in seen_paths:
                result.append(("M", item.a_path))
                seen_paths.add(item.a_path)
        # Untracked
        for path in repo.untracked_files:
            result.append(("?", path))
        # Dedupe by path, keep first status
        seen: set = set()
        unique: List[Tuple[str, str]] = []
        for status, path in result:
            if path not in seen:
                seen.add(path)
                unique.append((status, path))
        return unique
    except Exception:
        return []


def _stages_summary(stages: Dict[str, Any]) -> List[str]:
    """Build a short list of what was done from workflow stages."""
    lines: List[str] = []
    if "analysis" in stages and stages["analysis"].get("success"):
        lines.append("- **Task Analysis:** requirements analyzed (and optional architecture debate).")
    if "development" in stages and stages["development"].get("success"):
        lines.append("- **Development:** code implemented according to requirements.")
    if "review" in stages and stages["review"].get("success"):
        lines.append("- **Code Review:** code reviewed for quality and best practices.")
    if "bug_fixing" in stages and stages["bug_fixing"].get("success"):
        lines.append("- **Bug Fixing:** issues from review addressed.")
    if "version_control" in stages and stages["version_control"].get("success"):
        vc = stages["version_control"]
        commit_info = vc.get("commit_info") or {}
        msg = commit_info.get("message", "") if isinstance(commit_info, dict) else str(commit_info)
        if msg:
            lines.append(f"- **Version Control:** commit prepared — {msg.strip()[:200]}")
        else:
            lines.append("- **Version Control:** commit prepared.")
    return lines


def write_summary_md(
    project_path: str,
    task_description: str,
    workflow_result: Dict[str, Any],
) -> Optional[Path]:
    """Write task completion summary to <project_path>/summary/<timestamp>_<slug>.md.

    Creates summary folder under the target project if missing. Always writes a file
    (on success or failure) with task, timestamp, success/fail, what was done, files changed.

    Args:
        project_path: Target project root (e.g. target_projects/sample-webapp).
        task_description: Original task text.
        workflow_result: Full workflow result with 'success', 'stages', optionally 'error'.

    Returns:
        Path to written file, or None on write error.
    """
    base = Path(project_path).resolve()
    summary_dir = ensure_summary_dir(base)
    now = datetime.now(timezone.utc)
    ts = now.strftime("%Y-%m-%d_%H-%M-%S")
    slug = _slug_from_task(task_description)
    name = f"{ts}_{slug}.md"
    out = summary_dir / name

    success = workflow_result.get("success", False)
    stages = workflow_result.get("stages", {})
    error = workflow_result.get("error", "")

    stages_lines = _stages_summary(stages)
    changed = get_changed_files(str(base))

    parts = [
        "# Task summary",
        "",
        f"- **Task:** " + (task_description.strip()[:500] + ("…" if len(task_description.strip()) > 500 else "")),
        f"- **Project:** {base.name}",
        f"- **At:** {now.isoformat()}",
        f"- **Status:** " + ("Success" if success else "Failed"),
        "",
        "---",
        "",
        "## What was done",
        "",
    ]
    if stages_lines:
        parts.extend(stages_lines)
        parts.append("")
    else:
        parts.append("(No stages completed or workflow failed early.)")
        parts.append("")

    parts.extend([
        "---",
        "",
        "## Files changed",
        "",
    ])
    if changed:
        for status, path in changed:
            parts.append(f"- `{path}` ({status})")
        parts.append("")
    else:
        parts.append("(No changed files detected in project, or project is not a git repo.)")
        parts.append("")

    if error:
        parts.extend([
            "---",
            "",
            "## Error",
            "",
            "```",
            error.strip(),
            "```",
            "",
        ])

    try:
        out.write_text("\n".join(parts), encoding="utf-8")
        return out
    except Exception:
        return None
