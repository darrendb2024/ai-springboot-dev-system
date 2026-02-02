"""Project state store (RAG-like): analysis + context + design summary.

Persists and invalidates like cache; workflow loads state instead of
re-running analyze + design each run. Export PROJECT_STATE.md for Cursor.
"""

from pathlib import Path
from typing import Any, Dict, Optional


def _get_cache_config() -> tuple[Path, int, bool]:
    try:
        from .config import get_config
        cfg = get_config()
        cache_dir = Path(getattr(cfg.settings, "workspace_path", "./workspace"))
        cache_ttl = int(getattr(cfg.settings, "cache_ttl", 3600))
        cache_enabled = bool(getattr(cfg.settings, "cache_enabled", True))
        return cache_dir, cache_ttl, cache_enabled
    except Exception:
        return Path("./workspace"), 3600, False


def load_project_state(project_path: str) -> Optional[Dict[str, Any]]:
    """Load project state (analysis + context + design_summary) if valid.

    Used at workflow start to avoid re-running analysis and design.
    Invalidated when pom.xml or .cursorrules/prompt-guide change, or TTL expired.

    Returns:
        {"analysis": {...}, "context": str, "design_summary": str|None} or None
    """
    root = Path(project_path).resolve()
    if not root.is_dir():
        return None
    cache_dir, cache_ttl, cache_enabled = _get_cache_config()
    if not cache_enabled:
        return None
    try:
        from .project_cache import get_cached_state
        raw = get_cached_state(str(root), cache_dir, cache_ttl)
        if raw is None:
            return None
        analysis = raw.get("analysis")
        context = raw.get("context")
        if analysis is None or context is None:
            return None
        return {
            "analysis": analysis,
            "context": context,
            "design_summary": raw.get("design_summary"),
        }
    except Exception:
        return None


def save_project_state(
    project_path: str,
    analysis: Dict[str, Any],
    context: str,
    design_summary: Optional[str] = None,
) -> None:
    """Store project state for future runs."""
    root = Path(project_path).resolve()
    if not root.is_dir():
        return
    cache_dir, cache_ttl, cache_enabled = _get_cache_config()
    if not cache_enabled:
        return
    try:
        from .project_cache import set_cached_state
        set_cached_state(
            str(root),
            cache_dir,
            {
                "analysis": analysis,
                "context": context,
                "design_summary": design_summary,
            },
            cache_ttl,
        )
        _export_project_state_md(project_path, analysis, context, design_summary)
    except Exception:
        pass


def update_design_summary(project_path: str, design_summary: str) -> None:
    """Update only design_summary in stored state (e.g. after architecture debate)."""
    state = load_project_state(project_path)
    if state is None:
        return
    save_project_state(
        project_path,
        state["analysis"],
        state["context"],
        design_summary=design_summary,
    )


def _export_project_state_md(
    project_path: str,
    analysis: Dict[str, Any],
    context: str,
    design_summary: Optional[str],
) -> None:
    """Write PROJECT_STATE.md for Cursor / humans (optional, via config)."""
    try:
        from .config import get_config
        if not getattr(get_config().settings, "export_project_state_md", True):
            return
    except Exception:
        return
    root = Path(project_path).resolve()
    cache_dir, _, _ = _get_cache_config()
    out = cache_dir / "PROJECT_STATE.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    parts = [
        "# Project state (auto-updated)",
        "",
        "Used by AI workflow and Cursor. Avoid re-running analyze/design each run.",
        "",
        "## Analysis summary",
        "",
    ]
    proj = analysis.get("project_name") or root.name
    parts.append(f"- **Project:** {proj}")
    comp = analysis.get("components") or {}
    total = comp.get("total_components", 0)
    parts.append(f"- **Components:** {total} (controllers, services, repositories, entities, configs)")
    deps = analysis.get("dependencies") or {}
    sb = deps.get("springboot_version")
    jv = deps.get("java_version")
    if sb or jv:
        parts.append(f"- **Stack:** Spring Boot {sb or '?'}, Java {jv or '?'}")
    structure = analysis.get("structure") or {}
    bt = structure.get("build_tool")
    if bt:
        parts.append(f"- **Build:** {bt}")
    parts.extend(["", "## Project rules (excerpt)", ""])
    excerpt = (context or "")[:2000]
    if len((context or "")) > 2000:
        excerpt += "\n\n[... truncated; see .cursorrules and prompt-guide ...]"
    parts.append(excerpt or "(none)")
    if design_summary:
        parts.extend(["", "## Design / architecture summary", "", design_summary])
    parts.append("")
    try:
        out.write_text("\n".join(parts), encoding="utf-8")
    except Exception:
        pass
