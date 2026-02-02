# Project state (RAG-like) — Luôn cập nhật trạng thái thay đổi

Giúp AI workflow và Cursor **không phải chạy lại** "analyze project context" và "phân tích thiết kế" mỗi lần thực thi. Trạng thái được lưu, cập nhật khi project/rules thay đổi, và tái sử dụng giống RAG.

---

## 1. Tổng quan

| Trước | Sau |
|-------|-----|
| Mỗi run: load context, analyze project, (architecture debate) | **Lần 1:** analyze + context + (debate) → lưu state |
| Tốn thời gian + token mỗi lần | **Lần 2+:** load state → bỏ qua analyze/design nếu chưa đổi |
| Design summary không được giữ | Design summary lưu kèm state, inject vào task khi có |

- **Lưu gì:** analysis (structure, deps, components, config), context (.cursorrules, prompt-guide), design summary (từ architecture debate).
- **Invalidate khi:** `pom.xml` hoặc `.cursorrules` / `prompt-guide` thay đổi, hoặc TTL hết.
- **Cache:** `workspace/project_cache/` (analysis, context, **state**).
- **Export:** `workspace/PROJECT_STATE.md` (tùy `EXPORT_PROJECT_STATE_MD`).

---

## 2. Cấu hình

Trong `config/.env`:

```bash
CACHE_ENABLED=true
CACHE_TTL=3600
EXPORT_PROJECT_STATE_MD=true
```

- `CACHE_ENABLED=false` → không dùng project state (mỗi run analyze lại).
- `EXPORT_PROJECT_STATE_MD=false` → vẫn cache state nội bộ, nhưng không ghi `PROJECT_STATE.md`.

---

## 3. Dùng với Cursor

Để Cursor (AI) **luôn có** context mới nhất mà không cần bạn chạy lại analyze:

1. **@ mention `PROJECT_STATE.md`**  
   File nằm ở `workspace/PROJECT_STATE.md` (cùng `WORKSPACE_PATH`). Trong chat Cursor, gõ `@workspace/PROJECT_STATE.md` hoặc `@PROJECT_STATE.md` khi hỏi về project / design / rules.

2. **Cursor rule**  
   Thêm rule (ví dụ trong `.cursor/rules` hoặc `.cursorrules` của repo) gợi ý AI đọc file này khi làm việc trong project:
   ```
   When working in this project, consider workspace/PROJECT_STATE.md for
   current analysis summary, design/architecture decisions, and project rules.
   ```

3. **Optional — Memory (MCP)**  
   Có thể mở rộng: sau khi lưu state, đồng bộ tóm tắt (analysis + design) lên Cursor Memory (MCP). Khi đó AI có thể `search_nodes` / `open_nodes` theo project để lấy context mà không cần @ file.

---

## 4. Luồng workflow

1. **Workflow start**  
   - `load_project_state(project_path)`  
   - Nếu **hit:** dùng `analysis`, `context`, `design_summary` từ state → bỏ qua analyze + design.  
   - Nếu **miss:** chạy `SpringBootAnalyzer` (full), `load_project_context`, `save_project_state(analysis, context, None)`.

2. **Task analysis**  
   - Task đưa cho analyst đã gồm (nếu có): design summary + project rules + task.

3. **Sau architecture debate**  
   - `update_design_summary(project_path, debate_result["summary"])` → cập nhật state, lần chạy sau có design mới.

4. **Development**  
   - Developer nhận requirements + (nếu có) design summary + project rules.

---

## 5. Analysis folder + export MD (task phân tích)

- **Stage Task Analysis:** Thư mục `analysis/` nằm **trong target project** (ví dụ `target_projects/sample-webapp/analysis/`). Nếu chưa có thì tạo.
- Sau khi phân tích xong, ghi file MD: `<target_project>/analysis/YYYY-MM-DD_HH-mm-ss_<slug>.md` chứa task, analysis, và (nếu có) architecture debate summary.
- Util: `src/utils/analysis_export.py` — `ensure_analysis_dir`, `write_analysis_md`. Workflow gọi ngay sau Task Analysis.

## 6. Summary folder + export MD (sau khi hoàn thành task)

- **Sau khi workflow kết thúc:** Thư mục `summary/` nằm **trong target project** (ví dụ `target_projects/sample-webapp/summary/`). Nếu chưa có thì tạo.
- Ghi file MD: `<target_project>/summary/YYYY-MM-DD_HH-mm-ss_<slug>.md` chứa: task, status (Success/Failed), những gì đã làm (các stage), **danh sách file thay đổi** (từ git: modified, added, untracked, deleted), và (nếu lỗi) error.
- Util: `src/utils/summary_export.py` — `ensure_summary_dir`, `write_summary_md`, `get_changed_files`. Workflow gọi ngay trước khi return kết quả (cả khi success và failed). **Summary luôn được ghi khi workflow kết thúc**, và liệt kê file thay đổi (từ git) khi có — tức là summary tồn tại whenever có file thay đổi do ai-springboot-dev-system.
- Util: `src/utils/decision_export.py` — `ensure_decisions_dir`, `write_decision_md`. Sau **Architecture Debate** hoặc **Code Review Debate**, quyết định cuối cùng của moderator (summary) được ghi vào `<target_project>/decisions/<type>_<timestamp>_<slug>.md`.

## 7. File liên quan

- `src/utils/project_state.py` — load/save/update state, export `PROJECT_STATE.md`
- `src/utils/project_cache.py` — cache analysis, context, **state**; invalidate theo mtime + TTL
- `src/utils/analysis_export.py` — tạo `analysis/`, ghi MD phân tích cho từng task
- `src/utils/summary_export.py` — tạo `summary/`, ghi MD tóm tắt task + file thay đổi sau khi hoàn thành
- `src/workflows/development_crew.py` — gọi load/save/update state, inject design + context, export analysis MD và summary MD
- `workspace/project_cache/state_*.json` — state đã lưu
- `workspace/PROJECT_STATE.md` — bản tóm tắt cho người và Cursor
- `<target_project>/analysis/*.md` — từng bản phân tích task (theo thời gian), ví dụ `target_projects/sample-webapp/analysis/`
- `<target_project>/summary/*.md` — từng bản tóm tắt task (đã làm gì, file nào thay đổi), ví dụ `target_projects/sample-webapp/summary/`. Luôn được ghi khi workflow kết thúc; khi có file thay đổi thì summary sẽ liệt kê chúng.
- `<target_project>/decisions/*.md` — quyết định cuối cùng của moderator sau debate (architecture hoặc code_review), ví dụ `target_projects/sample-webapp/decisions/architecture_YYYY-MM-DD_<slug>.md`

---

## 8. Ghi chú

- Analysis **full** và **components** đều được cache; workflow dùng full cho state, components cho adaptive iterations (khi dùng state thì lấy từ full).
- Design summary chỉ được cập nhật khi chạy architecture debate (khi bật discussion). Nếu không debate, state vẫn có analysis + context.
- Đổi `pom.xml` hoặc rules → state bị invalidate → run tiếp theo sẽ analyze lại và ghi state mới.
