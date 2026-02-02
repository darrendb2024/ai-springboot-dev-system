# Max Iterations Optimization Guide

## Current Configuration

| Agent | max_iterations | Rationale |
|-------|----------------|-----------|
| **task_analyst** | 15 | Needs to read multiple files, analyze structure, understand context |
| **developer** | 10 | Writes/edits code, reads related files, runs Maven compile |
| **code_reviewer** | 5 | Reads code and provides feedback (fewer steps) |
| **bug_fixer** | 8 | Fixes issues after review (moderate complexity) |
| **version_control** | 3 | Prepares commit (minimal steps) |

## Understanding Iterations

**One iteration** = one reasoning cycle:
1. Agent thinks (calls LLM)
2. Agent decides action (e.g., call tool: read file, search, run command)
3. Receives tool result
4. Continues or finishes task

## Optimization Strategies

### 1. **Task-Based Adaptive Limits**

Adjust `max_iterations` based on task complexity:

```python
# In config/.env or agents_config.yaml
# Simple tasks (e.g., "Add a constant")
TASK_ANALYST_MAX_ITER_SIMPLE=8
DEVELOPER_MAX_ITER_SIMPLE=5

# Medium tasks (e.g., "Add new endpoint")
TASK_ANALYST_MAX_ITER_MEDIUM=15
DEVELOPER_MAX_ITER_MEDIUM=10

# Complex tasks (e.g., "Implement authentication")
TASK_ANALYST_MAX_ITER_COMPLEX=25
DEVELOPER_MAX_ITER_COMPLEX=20
```

**Implementation idea:**
```python
def get_task_complexity(task_description: str) -> str:
    """Estimate task complexity from description."""
    keywords_simple = ["add constant", "rename", "format", "comment"]
    keywords_complex = ["authentication", "migration", "refactor", "integration"]
    
    desc_lower = task_description.lower()
    if any(kw in desc_lower for kw in keywords_complex):
        return "complex"
    elif any(kw in desc_lower for kw in keywords_simple):
        return "simple"
    return "medium"
```

### 2. **Project Size-Based Adjustment**

Larger projects need more iterations for analysis:

```python
def adjust_for_project_size(base_iterations: int, project_analysis: dict) -> int:
    """Adjust iterations based on project size."""
    component_count = project_analysis.get("components", {}).get("total_components", 0)
    
    if component_count > 50:
        return int(base_iterations * 1.5)  # Large project: +50%
    elif component_count > 20:
        return int(base_iterations * 1.2)  # Medium project: +20%
    return base_iterations  # Small project: no change
```

### 3. **Early Stopping**

Agent should stop when task is complete (even if iterations remain):

**Current behavior:** Agent continues until max_iterations or explicit finish.

**Optimized:** Add clear completion signals in task descriptions:

```yaml
# In tasks_config.yaml
develop_code:
  description: |
    ...
    
    **IMPORTANT: Stop immediately when ALL requirements are implemented.**
    - If all code is written ✅
    - If all files are created/modified ✅
    - If compilation succeeds ✅
    → Return final answer with implementation summary
    
    Do NOT use remaining iterations if task is complete.
```

### 4. **Monitoring Actual Usage**

Track how many iterations agents actually use:

```python
# Add to workflow logging
def log_iteration_usage(agent_name: str, iterations_used: int, max_allowed: int):
    """Log iteration usage for tuning."""
    utilization = (iterations_used / max_allowed) * 100
    logger.info(f"{agent_name}: {iterations_used}/{max_allowed} iterations ({utilization:.1f}%)")
    
    if utilization > 90:
        logger.warning(f"{agent_name} nearly hit limit - consider increasing max_iterations")
    elif utilization < 30:
        logger.info(f"{agent_name} underutilized - could reduce max_iterations")
```

### 5. **Recommended Tuning Per Task Type**

| Task Type | task_analyst | developer | code_reviewer | bug_fixer |
|-----------|--------------|-----------|---------------|-----------|
| **Add constant/config** | 5 | 3 | 3 | 3 |
| **Add endpoint** | 10 | 8 | 5 | 5 |
| **Add entity + CRUD** | 15 | 12 | 5 | 8 |
| **Database migration** | 15 | 15 | 5 | 8 |
| **Security feature** | 20 | 18 | 8 | 10 |
| **Full module** | 25 | 25 | 10 | 12 |

### 6. **Cache Impact**

With **cache enabled** (✅ recommended):

- **First run**: Full analysis, uses more iterations
- **Subsequent runs**: Uses cache → saves 2-5 iterations in task_analyst
- **After pom.xml change**: Cache invalidated → back to full analysis

**Current cache settings:**
```env
CACHE_ENABLED=true
CACHE_TTL=3600  # 1 hour
```

**Optimization:**
- Increase `CACHE_TTL` for stable projects: `CACHE_TTL=7200` (2 hours) or `86400` (1 day)
- Disable cache during active development: `CACHE_ENABLED=false`

## Implementation Plan

### Phase 1: Add Iteration Monitoring (Immediate)

```python
# src/utils/iteration_monitor.py
import json
from pathlib import Path
from datetime import datetime

class IterationMonitor:
    def __init__(self, log_file: Path = Path("./logs/iterations.jsonl")):
        self.log_file = log_file
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def log_usage(self, agent_name: str, iterations_used: int, max_allowed: int, task_type: str):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent_name,
            "iterations_used": iterations_used,
            "max_allowed": max_allowed,
            "utilization_pct": (iterations_used / max_allowed) * 100,
            "task_type": task_type,
        }
        with open(self.log_file, "a") as f:
            f.write(json.dumps(entry) + "\n")
```

### Phase 2: Adaptive Limits (Next)

Add to `config/agents_config.yaml`:

```yaml
task_analyst:
  # Base limits for different complexity levels
  max_iterations:
    simple: 8
    medium: 15
    complex: 25
    default: 15
```

### Phase 3: Auto-Tuning (Future)

Analyze iteration logs and automatically adjust:

```python
def auto_tune_iterations(agent_name: str, history_days: int = 7) -> int:
    """Analyze recent runs and suggest optimal max_iterations."""
    # Read logs from last N days
    # Calculate P95 (95th percentile) of iterations_used
    # Add 20% buffer
    # Return recommended max_iterations
    pass
```

## Quick Wins

### 1. Reduce for Simple Tasks

If running simple tasks frequently:

```bash
# Edit config/agents_config.yaml
task_analyst:
  max_iterations: 10  # Down from 15

developer:
  max_iterations: 8   # Down from 10
```

### 2. Increase for Complex Projects

If working with large enterprise projects:

```bash
task_analyst:
  max_iterations: 20  # Up from 15

developer:
  max_iterations: 15  # Up from 10
```

### 3. Enable Verbose Logging

To see exactly how iterations are used:

```bash
# config/.env
LOG_LEVEL=DEBUG  # Shows each tool call and reasoning step
```

## Troubleshooting

### Agent hits max_iterations before finishing

**Symptoms:**
- Log shows "Maximum iterations reached"
- Task incomplete
- No final answer

**Solutions:**
1. Increase `max_iterations` for that agent by 5-10
2. Simplify task description
3. Check if agent is stuck in a loop (e.g., file not found → retry same path)

### Agent uses very few iterations

**Symptoms:**
- Completes in 2-3 iterations
- Task seems too simple for current settings

**Solutions:**
1. Reduce `max_iterations` to save tokens
2. Combine with other tasks for efficiency
3. Consider if task should be automated without AI

### Agent loops without progress

**Symptoms:**
- Uses many iterations but repeats same actions
- No new information gained

**Solutions:**
1. Add better error handling in tools
2. Improve task description clarity
3. Add explicit stopping conditions in task config

## Monitoring Dashboard (Future Enhancement)

Track iteration efficiency:

```
Agent Performance Report (Last 7 days)
─────────────────────────────────────────
task_analyst:
  Avg: 8.2 / 15 iterations (54.7%)
  P95: 13 iterations
  Tasks completed: 45/50 (90%)
  Recommendation: Optimal ✅

developer:
  Avg: 11.5 / 10 iterations (115%)
  P95: 15 iterations  
  Tasks completed: 38/50 (76%)
  Recommendation: Increase to 15 ⚠️
```

## Best Practices

✅ **DO:**
- Start with current defaults (task_analyst: 15, developer: 10)
- Monitor iteration usage in logs
- Adjust based on actual usage patterns
- Use cache for repeated analysis
- Add clear completion criteria in tasks

❌ **DON'T:**
- Set too low (agent can't finish) or too high (waste tokens)
- Use same limit for all agents (they have different needs)
- Forget to adjust when project size changes
- Ignore "Maximum iterations reached" warnings

## Summary

**Current settings are reasonable for most tasks.**

**Next steps:**
1. Run monitoring for 1-2 weeks
2. Analyze iteration usage patterns
3. Adjust specific agents based on data
4. Implement adaptive limits for task complexity

**Quick tuning without monitoring:**
- Small/simple projects: reduce by 20-30%
- Large/complex projects: increase by 30-50%
- Cache enabled: can reduce task_analyst by 20%
