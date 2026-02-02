"""Tests for project state (RAG-like), analysis export, and related cache."""

import pytest
from pathlib import Path
from unittest.mock import patch

from src.utils.analysis_export import ensure_analysis_dir, write_analysis_md
from src.utils.project_cache import (
    get_cached_state,
    set_cached_state,
    get_cached_analysis,
    set_cached_analysis,
)


@pytest.fixture
def project_dir(temp_dir, sample_pom_xml):
    """Create a minimal project with pom.xml."""
    (temp_dir / "pom.xml").write_text(sample_pom_xml)
    (temp_dir / "src" / "main" / "java").mkdir(parents=True)
    return temp_dir


@pytest.fixture
def cache_dir(temp_dir):
    """Temporary cache directory."""
    d = temp_dir / "cache"
    d.mkdir(parents=True)
    return d


class TestProjectCacheState:
    """Tests for get_cached_state / set_cached_state."""

    def test_state_miss(self, project_dir, cache_dir):
        assert get_cached_state(str(project_dir), cache_dir, 3600) is None

    def test_state_save_load(self, project_dir, cache_dir):
        data = {
            "analysis": {"project_name": "x", "components": {"total_components": 2}},
            "context": "rules here",
            "design_summary": "use REST",
        }
        set_cached_state(str(project_dir), cache_dir, data, 3600)
        out = get_cached_state(str(project_dir), cache_dir, 3600)
        assert out is not None
        assert out["analysis"]["project_name"] == "x"
        assert out["context"] == "rules here"
        assert out["design_summary"] == "use REST"


class TestProjectCacheAnalysisTypes:
    """Tests for analysis_type in get/set_cached_analysis."""

    def test_components_cached(self, project_dir, cache_dir, sample_pom_xml):
        (project_dir / "pom.xml").write_text(sample_pom_xml)
        comp = {"components": {"total_components": 3}, "project_name": "y"}
        set_cached_analysis(str(project_dir), cache_dir, comp, 3600, analysis_type="components")
        out = get_cached_analysis(str(project_dir), cache_dir, 3600, analysis_type="components")
        assert out is not None
        assert out["components"]["total_components"] == 3

    def test_full_and_components_separate(self, project_dir, cache_dir, sample_pom_xml):
        (project_dir / "pom.xml").write_text(sample_pom_xml)
        full = {"structure": {}, "project_name": "z"}
        set_cached_analysis(str(project_dir), cache_dir, full, 3600, analysis_type="full")
        comp = get_cached_analysis(str(project_dir), cache_dir, 3600, analysis_type="components")
        assert comp is None
        f = get_cached_analysis(str(project_dir), cache_dir, 3600, analysis_type="full")
        assert f is not None
        assert f["project_name"] == "z"


@patch("src.utils.config.get_config")
class TestProjectState:
    """Tests for load_project_state / save_project_state."""

    def test_load_miss_when_cache_disabled(self, mock_get_config, project_dir):
        mock_get_config.return_value.settings.cache_enabled = False
        mock_get_config.return_value.settings.cache_ttl = 3600
        mock_get_config.return_value.settings.workspace_path = str(project_dir / "cache")
        from src.utils.project_state import load_project_state

        assert load_project_state(str(project_dir)) is None

    def test_save_load_roundtrip(self, mock_get_config, project_dir, cache_dir):
        mock_get_config.return_value.settings.cache_enabled = True
        mock_get_config.return_value.settings.cache_ttl = 3600
        mock_get_config.return_value.settings.workspace_path = str(cache_dir)
        mock_get_config.return_value.settings.export_project_state_md = False
        from src.utils.project_state import load_project_state, save_project_state

        analysis = {"project_name": "p", "components": {"total_components": 1}}
        context = "rules"
        save_project_state(str(project_dir), analysis, context, design_summary="design")
        state = load_project_state(str(project_dir))
        assert state is not None
        assert state["analysis"]["project_name"] == "p"
        assert state["context"] == "rules"
        assert state["design_summary"] == "design"


class TestAnalysisExport:
    """Tests for analysis folder and MD export."""

    def test_ensure_analysis_dir_creates_folder(self, temp_dir):
        d = ensure_analysis_dir(temp_dir)
        assert d.is_dir()
        assert (temp_dir / "analysis").samefile(d)

    def test_ensure_analysis_dir_idempotent(self, temp_dir):
        d1 = ensure_analysis_dir(temp_dir)
        d2 = ensure_analysis_dir(temp_dir)
        assert d1.samefile(d2)

    def test_write_analysis_md_creates_file(self, temp_dir):
        out = write_analysis_md(
            str(temp_dir),
            "Add GET /api/ping",
            {"success": True, "analysis": "Use RestController, add /api/ping."},
        )
        assert out is not None
        assert out.exists()
        assert out.suffix == ".md"
        assert "analysis" in out.parts
        content = out.read_text(encoding="utf-8")
        assert "Task analysis" in content
        assert "Add GET /api/ping" in content
        assert "Use RestController" in content

    def test_write_analysis_md_skips_on_failure(self, temp_dir):
        out = write_analysis_md(
            str(temp_dir),
            "Add X",
            {"success": False, "error": "fail"},
        )
        assert out is None
        assert not (temp_dir / "analysis").exists()

    def test_write_analysis_md_includes_debate_summary(self, temp_dir):
        out = write_analysis_md(
            str(temp_dir),
            "Add endpoint",
            {
                "success": True,
                "analysis": "Analysis here.",
                "architecture_debate": {"summary": "Use REST."},
            },
        )
        assert out is not None
        content = out.read_text(encoding="utf-8")
        assert "Architecture debate" in content
        assert "Use REST." in content
