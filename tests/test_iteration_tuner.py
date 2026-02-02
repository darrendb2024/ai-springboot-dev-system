"""Tests for iteration tuning logic."""

import pytest
from src.utils.iteration_tuner import (
    estimate_task_complexity,
    estimate_project_size,
    get_recommended_iterations,
    get_adaptive_config,
)


class TestTaskComplexityEstimation:
    """Test task complexity estimation."""

    def test_simple_task_detection(self):
        """Test detection of simple tasks."""
        simple_tasks = [
            "Add constant for timeout value",
            "Rename variable userName to user_name",
            "Format code according to style guide",
            "Add comment explaining algorithm",
            "Fix typo in error message",
        ]
        for task in simple_tasks:
            assert estimate_task_complexity(task) == "simple"

    def test_medium_task_detection(self):
        """Test detection of medium complexity tasks."""
        medium_tasks = [
            "Add endpoint for user profile",
            "Add service for order processing",
            "Add repository for product data",
            "Add controller for admin panel",
            "Add validation for email format",
            "Implement method to calculate discount",
        ]
        for task in medium_tasks:
            assert estimate_task_complexity(task) == "medium"

    def test_complex_task_detection(self):
        """Test detection of complex tasks."""
        complex_tasks = [
            "Implement authentication using JWT",
            "Add database migration for user schema",
            "Refactor module to use microservices",
            "Integrate payment gateway with Stripe",
            "Implement feature for multi-tenant support",
            "Add entity with full CRUD operations",
        ]
        for task in complex_tasks:
            assert estimate_task_complexity(task) == "complex"

    def test_default_to_medium(self):
        """Test that unknown patterns default to medium."""
        unknown_task = "Do something unusual that we haven't seen"
        assert estimate_task_complexity(unknown_task) == "medium"


class TestProjectSizeEstimation:
    """Test project size estimation."""

    def test_small_project(self):
        """Test small project detection."""
        assert estimate_project_size(5) == "small"
        assert estimate_project_size(19) == "small"

    def test_medium_project(self):
        """Test medium project detection."""
        assert estimate_project_size(20) == "medium"
        assert estimate_project_size(35) == "medium"
        assert estimate_project_size(50) == "medium"

    def test_large_project(self):
        """Test large project detection."""
        assert estimate_project_size(51) == "large"
        assert estimate_project_size(100) == "large"


class TestRecommendedIterations:
    """Test recommended iterations calculation."""

    def test_task_analyst_iterations(self):
        """Test task_analyst iteration recommendations."""
        # Simple task, medium project
        assert get_recommended_iterations("task_analyst", "simple", "medium") == 8
        
        # Medium task, medium project
        assert get_recommended_iterations("task_analyst", "medium", "medium") == 15
        
        # Complex task, medium project
        assert get_recommended_iterations("task_analyst", "complex", "medium") == 25
        
        # Complex task, large project (25 * 1.3 = 32.5 → 32)
        assert get_recommended_iterations("task_analyst", "complex", "large") == 32

    def test_developer_iterations(self):
        """Test developer iteration recommendations."""
        # Simple task, small project (5 * 0.8 = 4)
        assert get_recommended_iterations("developer", "simple", "small") == 4
        
        # Medium task, medium project
        assert get_recommended_iterations("developer", "medium", "medium") == 10
        
        # Complex task, large project (20 * 1.3 = 26)
        assert get_recommended_iterations("developer", "complex", "large") == 26

    def test_minimum_iterations_enforced(self):
        """Test that minimum of 3 iterations is enforced."""
        # Even with very small multipliers, should never go below 3
        result = get_recommended_iterations("version_control", "simple", "small")
        assert result >= 3


class TestAdaptiveConfig:
    """Test full adaptive configuration generation."""

    def test_simple_task_small_project(self):
        """Test config for simple task on small project."""
        project_analysis = {
            "components": {"total_components": 10}
        }
        
        config = get_adaptive_config("Add constant for API timeout", project_analysis)
        
        # Check metadata
        assert config["metadata"]["task_complexity"] == "simple"
        assert config["metadata"]["project_size"] == "small"
        assert config["metadata"]["component_count"] == 10
        
        # Check agent limits are reduced for simple/small
        assert config["task_analyst"] < 15  # Below default
        assert config["developer"] < 10    # Below default

    def test_complex_task_large_project(self):
        """Test config for complex task on large project."""
        project_analysis = {
            "components": {"total_components": 75}
        }
        
        config = get_adaptive_config("Implement authentication with OAuth2", project_analysis)
        
        # Check metadata
        assert config["metadata"]["task_complexity"] == "complex"
        assert config["metadata"]["project_size"] == "large"
        assert config["metadata"]["component_count"] == 75
        
        # Check agent limits are increased for complex/large
        assert config["task_analyst"] > 15  # Above default
        assert config["developer"] > 10    # Above default

    def test_all_agents_included(self):
        """Test that all agents get iteration limits."""
        project_analysis = {"components": {"total_components": 30}}
        config = get_adaptive_config("Add service", project_analysis)
        
        required_agents = [
            "task_analyst",
            "developer",
            "code_reviewer",
            "bug_fixer",
            "version_control",
        ]
        
        for agent in required_agents:
            assert agent in config
            assert isinstance(config[agent], int)
            assert config[agent] >= 3  # Minimum


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
