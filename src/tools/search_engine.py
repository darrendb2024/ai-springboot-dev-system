"""Web search tool for version checks, docs lookup, and research."""

from typing import Any, Dict, List, Optional

from .base_tool import BaseDevTool
from pydantic import Field


class SearchEngine(BaseDevTool):
    """Perform web search to check versions, look up docs, or research."""

    name: str = "Search Engine"
    description: str = (
        "Searches the web to check package versions (PyPI, etc.), "
        "look up documentation, or research technical topics. "
        "Use for version checks (e.g. crewai, pyautogen, langchain, Spring Boot)."
    )

    max_results: int = Field(
        default=5,
        description="Maximum number of search results to return",
    )

    def _run(self, query: str, max_results: Optional[int] = None) -> Dict[str, Any]:
        """Run web search.

        Args:
            query: Search query (e.g. "crewai latest version PyPI", "Spring Boot 4").
            max_results: Override default max results.

        Returns:
            Search results with titles, snippets, and URLs.
        """
        from ..utils.logger import get_logger

        logger = get_logger()
        n = max_results if max_results is not None else self.max_results

        try:
            from ddgs import DDGS
        except ImportError:
            try:
                from duckduckgo_search import DDGS
            except ImportError:
                return {
                    "success": False,
                    "error": "ddgs or duckduckgo-search not installed. Run: pip install ddgs",
                    "query": query,
                }

        logger.tool_execution(self.name, f"query={query[:80]}...")

        try:
            ddgs = DDGS()
            rows = list(ddgs.text(query, max_results=n))
        except Exception as e:
            logger.tool_execution(self.name, "failed")
            return {
                "success": False,
                "error": str(e),
                "query": query,
            }

        results: List[Dict[str, str]] = []
        for r in rows:
            results.append({
                "title": r.get("title", ""),
                "href": r.get("href", ""),
                "body": (r.get("body") or "")[:500],
            })

        logger.tool_execution(self.name, "completed")
        return {
            "success": True,
            "query": query,
            "count": len(results),
            "results": results,
        }
