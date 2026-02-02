"""Classify task type to decide which workflow stages to run.

Task types:
- implementation: full flow (analysis → development → review → bug_fixing → version_control)
- review_only: analysis + code review (no development, no commit)
- insight: analysis only (no development, no review, no commit) — for learning, suggest, recommend
- schema_design: Technical Data Expert only — document/database design (no task analysis, no development)
"""

from pathlib import Path
from typing import Literal

TaskType = Literal["implementation", "review_only", "insight", "schema_design"]

# Keywords (lowercase) that suggest each type. Order matters: more specific first.
SCHEMA_DESIGN_KEYWORDS = [
    "schema design only", "database design only", "document database design",
    "technical data expert only", "data expert only", "schema only", "database design",
    "document database design", "mongodb schema", "collection design", "data model design",
    "design schema", "design database", "document design",
]
INSIGHT_KEYWORDS = [
    "insight", "learning", "learn", "analyze only", "suggest", "recommend",
    "give insight", "understand", "explain", "what is", "how does", "overview",
    "summary of", "documentation only", "no code change", "no implementation",
]
REVIEW_KEYWORDS = [
    "review code", "code review", "review the code", "review project",
    "review existing", "review current", "audit code", "code audit",
]


def classify_task(task_description: str) -> TaskType:
    """Classify task from description to determine which stages to run.

    Args:
        task_description: User task text.

    Returns:
        "schema_design" | "insight" | "review_only" | "implementation"
    """
    text = (task_description or "").strip().lower()
    if not text:
        return "implementation"

    # Schema / document database design only (Technical Data Expert)
    for kw in SCHEMA_DESIGN_KEYWORDS:
        if kw in text:
            return "schema_design"

    # Check review intent first (more specific)
    for kw in REVIEW_KEYWORDS:
        if kw in text:
            return "review_only"

    # Check insight / learning (no implementation)
    for kw in INSIGHT_KEYWORDS:
        if kw in text:
            return "insight"

    return "implementation"


def get_review_context(project_path: str, max_chars: int = 50000) -> str:
    """Get current code changes (git diff) or project context for code review stage.

    Used when task type is review_only: pass this as code_changes to the reviewer.

    Args:
        project_path: Target project root.
        max_chars: Max length of context string (to avoid token overflow).

    Returns:
        String describing changes (git diff) or a short project snapshot.
    """
    project_path = Path(project_path).resolve()
    if not (project_path / ".git").exists():
        return "Project is not a git repository. No diff available."

    try:
        from git import Repo
        repo = Repo(str(project_path))
        # Staged + unstaged diff
        try:
            diff_staged = repo.git.diff("--cached", "--no-color")
        except Exception:
            diff_staged = ""
        try:
            diff_working = repo.git.diff("--no-color")
        except Exception:
            diff_working = ""

        out_parts = []
        if diff_staged.strip():
            out_parts.append("## Staged changes (git diff --cached)\n\n```\n" + diff_staged.strip() + "\n```")
        if diff_working.strip():
            out_parts.append("## Unstaged changes (git diff)\n\n```\n" + diff_working.strip() + "\n```")
        if not out_parts:
            out_parts.append("No local changes (working tree clean). Review latest commit or specify files.")
            try:
                last = repo.head.commit
                out_parts.append("\nLatest commit: " + last.hexsha[:7] + " " + (last.message or "").strip()[:200])
            except Exception:
                pass

        result = "\n\n".join(out_parts)
        if len(result) > max_chars:
            result = result[:max_chars] + "\n\n... (truncated)"
        return result
    except Exception as e:
        return f"Could not get git diff: {e}"
