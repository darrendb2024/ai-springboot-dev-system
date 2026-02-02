"""Adaptive max_iterations tuning based on task complexity."""

from typing import Dict


def estimate_task_complexity(task_description: str) -> str:
    """Estimate task complexity from description.
    
    Args:
        task_description: The task description text
        
    Returns:
        Complexity level: "simple", "medium", or "complex"
    """
    desc_lower = task_description.lower()
    
    # Keywords indicating simple tasks
    simple_keywords = [
        "add constant", "add config", "rename", "format", "comment",
        "fix typo", "update message", "change text", "add log"
    ]
    
    # Keywords indicating complex tasks
    complex_keywords = [
        "authentication", "authorization", "security", "migration",
        "refactor module", "integrate", "implement feature", "add entity with crud",
        "database schema", "add microservice", "implement workflow",
        "multi-step", "full implementation"
    ]
    
    # Keywords indicating medium complexity
    medium_keywords = [
        "add endpoint", "add service", "add repository", "add controller",
        "add validation", "add test", "implement method", "add dto"
    ]
    
    # Check for complexity indicators
    if any(kw in desc_lower for kw in complex_keywords):
        return "complex"
    elif any(kw in desc_lower for kw in simple_keywords):
        return "simple"
    elif any(kw in desc_lower for kw in medium_keywords):
        return "medium"
    
    # Default to medium for unknown patterns
    return "medium"


def get_recommended_iterations(
    agent_name: str,
    task_complexity: str,
    project_size: str = "medium"
) -> int:
    """Get recommended max_iterations for agent based on task and project.
    
    Args:
        agent_name: Name of the agent (task_analyst, developer, etc.)
        task_complexity: Complexity level (simple, medium, complex)
        project_size: Project size (small, medium, large)
        
    Returns:
        Recommended max_iterations value
    """
    # Base recommendations by agent and complexity
    base_limits = {
        "task_analyst": {
            "simple": 8,
            "medium": 15,
            "complex": 25,
        },
        "developer": {
            "simple": 5,
            "medium": 10,
            "complex": 20,
        },
        "code_reviewer": {
            "simple": 3,
            "medium": 5,
            "complex": 8,
        },
        "bug_fixer": {
            "simple": 5,
            "medium": 8,
            "complex": 12,
        },
        "version_control": {
            "simple": 2,
            "medium": 3,
            "complex": 5,
        },
    }
    
    # Get base limit
    if agent_name not in base_limits:
        return 10  # Default fallback
    
    base = base_limits[agent_name].get(task_complexity, 10)
    
    # Adjust for project size
    size_multipliers = {
        "small": 0.8,   # -20%
        "medium": 1.0,  # No change
        "large": 1.3,   # +30%
    }
    
    multiplier = size_multipliers.get(project_size, 1.0)
    adjusted = int(base * multiplier)
    
    # Ensure minimum of 3 iterations
    return max(3, adjusted)


def estimate_project_size(component_count: int) -> str:
    """Estimate project size from component count.
    
    Args:
        component_count: Total number of components (controllers, services, entities, etc.)
        
    Returns:
        Size category: "small", "medium", or "large"
    """
    if component_count > 50:
        return "large"
    elif component_count > 20:
        return "medium"
    return "small"


def get_adaptive_config(
    task_description: str,
    project_analysis: Dict
) -> Dict[str, int]:
    """Get adaptive max_iterations config for all agents.
    
    Args:
        task_description: The task description
        project_analysis: Project analysis results from SpringBootAnalyzer
        
    Returns:
        Dictionary mapping agent names to recommended max_iterations
    """
    complexity = estimate_task_complexity(task_description)
    
    component_count = project_analysis.get("components", {}).get("total_components", 0)
    project_size = estimate_project_size(component_count)
    
    return {
        "task_analyst": get_recommended_iterations("task_analyst", complexity, project_size),
        "developer": get_recommended_iterations("developer", complexity, project_size),
        "code_reviewer": get_recommended_iterations("code_reviewer", complexity, project_size),
        "bug_fixer": get_recommended_iterations("bug_fixer", complexity, project_size),
        "version_control": get_recommended_iterations("version_control", complexity, project_size),
        "metadata": {
            "task_complexity": complexity,
            "project_size": project_size,
            "component_count": component_count,
        }
    }


# Quick reference for manual tuning
TUNING_QUICK_REFERENCE = """
Max Iterations Quick Reference
===============================

Too Low (agent hits limit before finishing):
  → Increase by 5-10 for that agent

Too High (agent finishes early, wastes tokens):
  → Decrease by 20-30%

Agent stuck in loop:
  → Check tool errors, improve task description
  → Don't just increase iterations

Performance vs Quality trade-off:
  - Lower iterations = faster, cheaper, may be incomplete
  - Higher iterations = slower, more thorough, higher token cost

Recommended starting points:
  - task_analyst: 15 (needs to read/analyze)
  - developer: 10 (implements features)
  - code_reviewer: 5 (provides feedback)
  - bug_fixer: 8 (fixes issues)
  - version_control: 3 (prepares commits)
"""
