# Troubleshooting Guide

## Common Warnings and Errors

### 1. CrewAI EventsBus Warning

**Warning:**
```
[CrewAIEventsBus] Warning: Ending event 'tool_usage_finished' emitted with empty scope stack. Missing starting event?
```

#### Explanation

CrewAI tracks tool execution lifecycle using internal events:
```
tool_usage_started → [tool execution] → tool_usage_finished
```

Warning xuất hiện khi:
- Event "finished" được emit nhưng không tìm thấy corresponding "started" event
- Scope stack bị empty (có thể do exception, concurrent execution, hoặc framework bug)

#### Impact

⚠️ **This is HARMLESS:**
- Chỉ là warning từ CrewAI internal telemetry
- Không ảnh hưởng tool execution
- Không làm hỏng workflow
- Tools vẫn chạy và return kết quả đúng

Có thể ảnh hưởng:
- CrewAI's internal metrics/logging
- Event-based debugging trong CrewAI framework

#### Solution

**Option A: Suppress Warning (Recommended for production)**

Warning này đã được **automatically suppressed** trong system qua `logging_config.py`:

```python
# src/utils/logging_config.py
class CrewAIEventsBusFilter(logging.Filter):
    def filter(self, record):
        if record.name == "CrewAIEventsBus":
            if "empty scope stack" in record.getMessage():
                return False  # Suppress
        return True
```

**Enabled by default** trong `src/main.py`:
```python
configure_logging(log_level="INFO", suppress_crewai_warnings=True)
```

**Option B: Keep Warnings (For debugging)**

Nếu muốn xem full warnings để debug:

1. Disable suppression trong code:
   ```python
   # src/main.py
   configure_logging(log_level="INFO", suppress_crewai_warnings=False)
   ```

2. Hoặc override via environment:
   ```bash
   export SUPPRESS_CREWAI_WARNINGS=false
   ```

**Option C: Upgrade CrewAI**

Check for updates:
```bash
pip install --upgrade crewai crewai-tools
```

Current required version: `crewai>=0.28.0`

#### Root Causes (Technical Deep Dive)

Có thể do:

1. **Tool Exception Handling**
   - Tool raises exception → started event emitted nhưng finished event không paired đúng
   - Our `BaseDevTool` handle exceptions trong `_handle_error()` và return dict
   - CrewAI's internal event tracking có thể bị confused

2. **Concurrent Tool Execution**
   - Multiple agents chạy song song
   - Event stack bị interleaved
   - CrewAI's event bus không fully thread-safe cho concurrent tools

3. **CrewAI Framework Bug**
   - Known issue trong một số versions
   - Event lifecycle tracking không hoàn hảo
   - Fixed trong newer versions

4. **Custom Tool Implementation**
   - Chúng ta override `BaseTool._run()` method
   - CrewAI expects specific event emission pattern
   - Our implementation might bypass some event emissions

#### Verification

Check if warning still appears:

```bash
# Run with suppression (default)
python src/main.py --project /path/to/project --task "Simple task"
# Should NOT see warning

# Run without suppression (for debugging)
# Edit src/main.py: suppress_crewai_warnings=False
python src/main.py --project /path/to/project --task "Simple task"
# Should see warning if it still occurs
```

---

### 2. Tool Execution Errors

**Error:**
```
FileOperations._run() missing 1 required positional argument: 'operation'
```

#### Explanation

Agent gọi tool nhưng không truyền required argument `operation`.

#### Solution

✅ **FIXED** - Tất cả tools giờ validate arguments và return helpful errors:

```python
def _run(self, operation: Optional[str] = None, **kwargs):
    if operation is None or not str(operation).strip():
        return {
            "success": False,
            "error": "Missing required argument 'operation'",
            "hint": "Specify operation: read, write, list, etc.",
            "available_operations": [...]
        }
```

**Files updated:**
- ✅ `src/tools/file_operations.py`
- ✅ `src/tools/maven_tool.py`
- ✅ `src/tools/git_operations.py`

---

### 3. Cache Issues

**Issue:**
```
Cache cho project analysis nhưng code thay đổi
```

#### Solution

Cache tự động invalidate khi:
- `pom.xml` modified time thay đổi
- `.cursorrules` modified time thay đổi
- `prompt-guide/` files thay đổi
- TTL expires

**Manual cache clear:**
```bash
rm -rf .cache/
```

---

### 4. Agent Stuck / Không hoàn thành task

**Issue:**
```
Agent reaches max_iterations but task not complete
```

#### Diagnosis

Check logs:
```
Task Analyst completed in 15/15 iterations (reached limit)
```

#### Solution

✅ **FIXED** với Adaptive Iterations:
- System tự động tăng iterations cho complex tasks
- Task analyst: 8-25 iterations (adaptive)
- Developer: 5-20 iterations (adaptive)

**Manual override** (nếu cần):
```yaml
# config/agents_config.yaml
task_analyst:
  max_iterations: 30  # Tăng nếu cần
```

**Or disable adaptive:**
```env
# .env
ENABLE_ADAPTIVE_ITERATIONS=false
```

---

### 5. Path Resolution Issues

**Issue:**
```
File edits không xuất hiện trong target project
```

#### Cause
System sử dụng **default project** từ config thay vì project được specify.

#### Solution

**Always use absolute path:**
```bash
python src/main.py \
  --project /Users/dari/developer/work/gp-admin-service \
  --task "Your task"
```

**Or update config:**
```env
# config/.env
TARGET_PROJECT_PATH=/Users/dari/developer/work/gp-admin-service
```

---

## Performance Diagnostics

### Check Iteration Efficiency

Look for patterns trong logs:

**✅ Good (task hoàn thành sớm):**
```
Task Analyst completed in 8/15 iterations
Developer completed in 5/10 iterations
```
→ Có thể giảm iterations cho task type này

**⚠️ Marginal (gần hit limit):**
```
Task Analyst completed in 14/15 iterations
Developer completed in 9/10 iterations
```
→ Iterations vừa đủ, monitor thêm

**❌ Bad (hit limit):**
```
Task Analyst completed in 15/15 iterations (reached limit)
Developer completed in 10/10 iterations (reached limit)
```
→ Task chưa hoàn thành, cần tăng iterations

### Check Cache Effectiveness

**First run:**
```
Analyzing SpringBoot project structure...
Loading project context from .cursorrules...
```

**Subsequent runs (with cache):**
```
Using cached project analysis (age: 5 minutes)
Using cached project context (age: 5 minutes)
```

If NOT seeing cache messages → check `CACHE_ENABLED=true` trong `.env`

---

## Debug Mode

Enable detailed logging:

```env
# .env
LOG_LEVEL=DEBUG
SUPPRESS_CREWAI_WARNINGS=false
```

Khi debug, check:
1. **Agent reasoning**: Full thought process
2. **Tool calls**: Input arguments và outputs
3. **Iteration tracking**: Số iterations thực tế sử dụng
4. **Cache hit/miss**: Xác nhận cache hoạt động

---

## Getting Help

### Logs Location

- **Console output**: Real-time trong terminal
- **File logs**: `logs/app.log` (nếu configured)
- **Iteration tracking**: Future feature - `logs/iterations.jsonl`

### Report Issues

Khi report issues, bao gồm:
1. **Task description** đã dùng
2. **Project path** (absolute)
3. **Error message** hoặc warning đầy đủ
4. **Log context** (10-20 lines trước và sau lỗi)
5. **Config** (`.env` và `agents_config.yaml` settings)

### Debug Checklist

- [ ] Check absolute project path được sử dụng
- [ ] Verify `pom.xml` exists trong project path
- [ ] Check cache status (`.cache/` directory)
- [ ] Review agent iterations (có đủ không)
- [ ] Validate tool argument handling
- [ ] Check CrewAI/AutoGen versions
- [ ] Review logs với `LOG_LEVEL=DEBUG`

---

## Quick Fixes

### Reset Everything
```bash
# Clear cache
rm -rf .cache/

# Reset to default config
cp config/.env.example config/.env

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Verify Installation
```bash
python scripts/check_install.py
```

### Test với Simple Task
```bash
python src/main.py \
  --project /Users/dari/developer/work/gp-admin-service \
  --task "Add a constant MAX_RETRY = 3 to AdminServiceApplication"
```

Should complete trong < 1 minute với adaptive iterations.

---

**Last Updated**: 2026-01-30
