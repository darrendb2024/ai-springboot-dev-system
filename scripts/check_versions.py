#!/usr/bin/env python3
"""
Use the SearchEngine tool to check versions of crewai, pyautogen, langchain,
Spring Boot, etc. Compares with requirements.txt and installed versions.
Run from project root: python scripts/check_versions.py
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load env before any app imports
_env = PROJECT_ROOT / "config" / ".env"
if _env.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(_env)
    except Exception:
        pass



VERSION_QUERIES = [
    ("crewai", "site:pypi.org crewai"),
    ("crewai-tools", "site:pypi.org crewai-tools"),
    ("pyautogen", "site:pypi.org pyautogen"),
    ("langchain", "site:pypi.org langchain"),
    ("langchain-openai", "site:pypi.org langchain-openai"),
    ("Spring Boot", "Spring Boot latest version"),
]


def run_search_engine(query: str, max_results: int = 3) -> dict:
    """Use SearchEngine tool to run a web search."""
    from src.tools.search_engine import SearchEngine
    tool = SearchEngine(max_results=max_results)
    return tool._run(query=query, max_results=max_results)


def pip_show(package: str) -> str | None:
    """Get installed version of a package via pip show."""
    r = subprocess.run(
        [sys.executable, "-m", "pip", "show", package],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
    )
    if r.returncode != 0:
        return None
    for line in (r.stdout or "").splitlines():
        if line.lower().startswith("version:"):
            return line.split(":", 1)[1].strip()
    return None


def req_constraint(package: str) -> str | None:
    """Get version constraint from requirements.txt."""
    req = PROJECT_ROOT / "requirements.txt"
    if not req.exists():
        return None
    name = package.lower().replace("_", "-")
    pat = re.compile(rf"^{re.escape(name)}\s*([^\s#]+)", re.I)
    for line in req.read_text().splitlines():
        m = pat.match(line.strip())
        if m:
            return m.group(1).strip()
    return None


def extract_version_from_results(data: dict) -> str | None:
    """Heuristic: try to extract a version (x.y.z) from search results."""
    if not data.get("success") or not data.get("results"):
        return None
    combined = " ".join(
        (r.get("body") or "") + " " + (r.get("title") or "")
        for r in data["results"]
    )
    # Prefer PyPI-style x.y.z
    m = re.search(r"\b(\d+\.\d+(?:\.\d+)?)\b", combined)
    return m.group(1) if m else None


def main() -> None:
    print("=" * 70)
    print("Version check via SearchEngine tool")
    print("=" * 70)

    for label, query in VERSION_QUERIES:
        print(f"\n[{label}]")
        print(f"  Query: {query}")
        res = run_search_engine(query, max_results=3)
        if not res.get("success"):
            print(f"  Search: FAIL - {res.get('error', 'unknown')}")
            continue
        print(f"  Search: OK ({res.get('count', 0)} results)")
        hint = extract_version_from_results(res)
        if hint:
            print(f"  Hint (from snippets): {hint}")
        for i, r in enumerate(res.get("results") or [], 1):
            title = (r.get("title") or "")[:60]
            href = r.get("href") or ""
            print(f"    {i}. {title}")
            if href:
                print(f"       {href}")

    print("\n" + "-" * 70)
    print("Installed (pip) vs requirements.txt")
    print("-" * 70)

    packages = ["crewai", "crewai-tools", "pyautogen", "langchain", "langchain-openai", "langchain-anthropic"]
    for pkg in packages:
        inst = pip_show(pkg)
        req = req_constraint(pkg)
        req_s = req or "—"
        inst_s = inst or "—"
        print(f"  {pkg}: installed={inst_s}  |  requirements={req_s}")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
