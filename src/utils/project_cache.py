"""File-based cache for project analysis and project context.

Reduces repeated work when running the system multiple times on the same project:
- SpringBoot analysis (structure, dependencies, components) is cached and invalidated when pom.xml changes.
- Project context (.cursorrules, prompt-guide) is cached and invalidated when those files change.
"""

import hashlib
import json
import time
from pathlib import Path
from typing import Any, Dict, Optional


def _cache_dir(base_dir: Path) -> Path:
    """Return the project cache directory, creating if needed."""
    d = Path(base_dir) / "project_cache"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _project_key(project_path: str) -> str:
    """Stable short key for project path (for filenames)."""
    resolved = Path(project_path).resolve()
    return hashlib.sha256(str(resolved).encode()).hexdigest()[:16]


def _pom_mtime(project_dir: Path) -> float:
    """Last modified time of pom.xml, or 0 if missing."""
    p = project_dir / "pom.xml"
    return p.stat().st_mtime if p.exists() else 0.0


def _context_mtime(project_dir: Path) -> float:
    """Max mtime of .cursorrules and prompt-guide files (for invalidation)."""
    t = 0.0
    cursorrules = project_dir / ".cursorrules"
    if cursorrules.exists():
        t = max(t, cursorrules.stat().st_mtime)
    guide_dir = project_dir / "prompt-guide"
    if guide_dir.is_dir():
        for f in guide_dir.rglob("*"):
            if f.is_file():
                t = max(t, f.stat().st_mtime)
    return t


def get_cached_analysis(
    project_path: str,
    cache_dir: Path,
    ttl_seconds: int,
    analysis_type: str = "full",
) -> Optional[Dict[str, Any]]:
    """Return cached SpringBoot analysis if valid and not expired.

    Invalidated when pom.xml mtime changes or TTL expired.
    analysis_type: "full", "components", "structure", "dependencies", "config".
    """
    project_dir = Path(project_path).resolve()
    if not project_dir.is_dir():
        return None
    key = _project_key(project_path)
    atype = analysis_type if analysis_type in ("full", "components") else "full"
    file_path = _cache_dir(cache_dir) / f"analysis_{key}_{atype}.json"
    if not file_path.exists() and atype == "full":
        legacy = _cache_dir(cache_dir) / f"analysis_{key}.json"
        if legacy.exists():
            file_path = legacy
    if not file_path.exists():
        return None
    try:
        raw = file_path.read_text(encoding="utf-8")
        entry = json.loads(raw)
    except Exception:
        file_path.unlink(missing_ok=True)
        return None
    pom_mtime = entry.get("pom_mtime")
    expires = entry.get("expires", 0)
    if time.time() > expires:
        file_path.unlink(missing_ok=True)
        return None
    if pom_mtime != _pom_mtime(project_dir):
        file_path.unlink(missing_ok=True)
        return None
    return entry.get("data")


def set_cached_analysis(
    project_path: str,
    cache_dir: Path,
    data: Dict[str, Any],
    ttl_seconds: int,
    analysis_type: str = "full",
) -> None:
    """Store SpringBoot analysis in cache."""
    project_dir = Path(project_path).resolve()
    key = _project_key(project_path)
    atype = analysis_type if analysis_type in ("full", "components") else "full"
    file_path = _cache_dir(cache_dir) / f"analysis_{key}_{atype}.json"
    entry = {
        "pom_mtime": _pom_mtime(project_dir),
        "expires": time.time() + ttl_seconds,
        "data": data,
    }
    try:
        file_path.write_text(json.dumps(entry, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def get_cached_project_context(
    project_path: str,
    cache_dir: Path,
    ttl_seconds: int,
) -> Optional[str]:
    """Return cached project context string if valid and not expired.

    Invalidated when .cursorrules or prompt-guide files change or TTL expired.
    """
    project_dir = Path(project_path).resolve()
    if not project_dir.is_dir():
        return None
    key = _project_key(project_path)
    file_path = _cache_dir(cache_dir) / f"context_{key}.json"
    if not file_path.exists():
        return None
    try:
        raw = file_path.read_text(encoding="utf-8")
        entry = json.loads(raw)
    except Exception:
        file_path.unlink(missing_ok=True)
        return None
    context_mtime = entry.get("context_mtime")
    expires = entry.get("expires", 0)
    if time.time() > expires:
        file_path.unlink(missing_ok=True)
        return None
    if context_mtime != _context_mtime(project_dir):
        file_path.unlink(missing_ok=True)
        return None
    return entry.get("data")


def set_cached_project_context(
    project_path: str,
    cache_dir: Path,
    data: str,
    ttl_seconds: int,
) -> None:
    """Store project context in cache."""
    project_dir = Path(project_path).resolve()
    key = _project_key(project_path)
    file_path = _cache_dir(cache_dir) / f"context_{key}.json"
    entry = {
        "context_mtime": _context_mtime(project_dir),
        "expires": time.time() + ttl_seconds,
        "data": data,
    }
    try:
        file_path.write_text(json.dumps(entry, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def get_cached_state(
    project_path: str,
    cache_dir: Path,
    ttl_seconds: int,
) -> Optional[Dict[str, Any]]:
    """Return cached project state (analysis + context + design_summary) if valid.

    Invalidated when pom.xml or .cursorrules/prompt-guide change, or TTL expired.
    """
    project_dir = Path(project_path).resolve()
    if not project_dir.is_dir():
        return None
    key = _project_key(project_path)
    file_path = _cache_dir(cache_dir) / f"state_{key}.json"
    if not file_path.exists():
        return None
    try:
        raw = file_path.read_text(encoding="utf-8")
        entry = json.loads(raw)
    except Exception:
        file_path.unlink(missing_ok=True)
        return None
    pom_mtime = entry.get("pom_mtime")
    context_mtime = entry.get("context_mtime")
    expires = entry.get("expires", 0)
    if time.time() > expires:
        file_path.unlink(missing_ok=True)
        return None
    if pom_mtime != _pom_mtime(project_dir) or context_mtime != _context_mtime(project_dir):
        file_path.unlink(missing_ok=True)
        return None
    return entry.get("data")


def set_cached_state(
    project_path: str,
    cache_dir: Path,
    data: Dict[str, Any],
    ttl_seconds: int,
) -> None:
    """Store project state (analysis + context + design_summary)."""
    project_dir = Path(project_path).resolve()
    key = _project_key(project_path)
    file_path = _cache_dir(cache_dir) / f"state_{key}.json"
    entry = {
        "pom_mtime": _pom_mtime(project_dir),
        "context_mtime": _context_mtime(project_dir),
        "expires": time.time() + ttl_seconds,
        "data": data,
    }
    try:
        file_path.write_text(json.dumps(entry, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass
