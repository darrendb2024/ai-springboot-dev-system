"""Load project rules and prompt-guide from target project for AI context."""

from pathlib import Path
from typing import Optional

# Max chars to include (avoid token overflow); rules are summarized if needed
MAX_CURSORRULES_CHARS = 12_000
MAX_PROMPT_GUIDE_CHARS = 6_000


def _read_file_safe(path: Path, max_chars: Optional[int] = None) -> str:
    """Read file content, optionally truncating."""
    if not path.is_file():
        return ""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        if max_chars and len(text) > max_chars:
            text = text[:max_chars] + "\n\n[... truncated for context length ...]"
        return text.strip()
    except Exception:
        return ""


def _load_project_context_uncached(root: Path) -> str:
    """Load .cursorrules and prompt-guide from disk (no cache)."""
    parts = []

    cursorrules = root / ".cursorrules"
    if cursorrules.is_file():
        content = _read_file_safe(cursorrules, MAX_CURSORRULES_CHARS)
        if content:
            parts.append("## Project rules (.cursorrules)\n" + content)

    guide_dir = root / "prompt-guide"
    if guide_dir.is_dir():
        guide_parts = []
        quick = guide_dir / "quick-reference.md"
        if quick.is_file():
            guide_parts.append(_read_file_safe(quick, 3000))
        template = guide_dir / "templates" / "01-new-feature.md"
        if template.is_file():
            guide_parts.append(_read_file_safe(template, 3000))
        if guide_parts:
            combined = "\n\n---\n\n".join(guide_parts)
            if len(combined) > MAX_PROMPT_GUIDE_CHARS:
                combined = combined[:MAX_PROMPT_GUIDE_CHARS] + "\n\n[... truncated ...]"
            parts.append("## Prompt guide (quick-reference & new-feature template)\n" + combined)

    if not parts:
        return ""
    return "\n\n---\n\n".join(parts)


def load_project_context(project_path: str) -> str:
    """Load .cursorrules and prompt-guide from target project.

    Used so agents follow project rules and prompt-guide when executing tasks.
    Results are cached (when config is available) and invalidated when
    .cursorrules or prompt-guide files change.

    Args:
        project_path: Absolute or relative path to the target project root.

    Returns:
        Combined context string (empty if no files found).
    """
    root = Path(project_path).resolve()
    if not root.is_dir():
        return ""

    try:
        from .config import get_config
        from .project_cache import (
            get_cached_project_context,
            set_cached_project_context,
        )
        config = get_config()
        if getattr(config.settings, "cache_enabled", True):
            cache_dir = Path(getattr(config.settings, "workspace_path", "./workspace"))
            cache_ttl = getattr(config.settings, "cache_ttl", 3600)
            cached = get_cached_project_context(str(root), cache_dir, cache_ttl)
            if cached is not None:
                return cached
            content = _load_project_context_uncached(root)
            if content:
                set_cached_project_context(str(root), cache_dir, content, cache_ttl)
            return content
    except Exception:
        pass

    return _load_project_context_uncached(root)
