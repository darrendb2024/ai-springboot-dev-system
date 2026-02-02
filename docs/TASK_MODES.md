# Chế độ task (Task modes)

Hệ thống tự phân loại task theo mô tả và **chỉ chạy các stage cần thiết** (có thể lược bỏ Development, Bug Fixing, Version Control khi không cần implement code).

---

## 1. Bốn loại task

| Loại | Khi nào | Stages chạy |
|------|--------|-------------|
| **implementation** | Task yêu cầu thêm/sửa code (mặc định) | Analysis → Development → Code Review → Bug Fixing (nếu cần) → Version Control |
| **review_only** | Task chỉ yêu cầu review code | Analysis → Code Review (trên thay đổi hiện tại / git diff) — bỏ qua Development, Bug Fixing, Version Control |
| **insight** | Task chỉ cần phân tích / gợi ý / học (không implement) | Chỉ Analysis (và optional Architecture Debate) — bỏ qua Development, Review, Bug Fixing, Version Control |
| **schema_design** | Task chỉ cần thiết kế document/database (MongoDB schema, data model) | **Chỉ Technical Data Expert** — không Task Analysis, không debate, không Development. Kết quả ghi vào `<target_project>/analysis/` và `summary/`. |

---

## 2. Cách phân loại (keyword trong mô tả task)

- **schema_design:** có từ như `schema design only`, `database design only`, `document database design`, `technical data expert only`, `mongodb schema`, `collection design`, `data model design`, `design schema`, `design database`, …
- **review_only:** có từ như `review code`, `code review`, `review the code`, `review project`, `audit code`, …
- **insight:** có từ như `insight`, `learning`, `learn`, `analyze only`, `suggest`, `recommend`, `explain`, `what is`, `how does`, `overview`, `summary of`, `no code change`, `no implementation`, …
- **implementation:** các task còn lại (thêm/sửa code, implement, add, create, fix, …).

Phân loại dựa trên từ khóa (không gọi LLM), ưu tiên **schema_design** → **review_only** → **insight**, còn lại là **implementation**.

---

## 3. Chỉ chạy Technical Data Expert (--schema-only)

Khi bạn **chỉ muốn thiết kế document/database** (MongoDB schema, collections, data model) mà không chạy Task Analysis hay Development:

```bash
# Bắt buộc chạy chỉ Technical Data Expert (bỏ qua phân loại task)
./venv/bin/python -m src.main --schema-only --task "Design MongoDB schema for a slot game" -p target_projects/sample-webapp --no-approval

# Hoặc dùng task mô tả rõ "database design" → tự phân loại schema_design
./venv/bin/python -m src.main --task "Document database design for user profiles and sessions" -p target_projects/sample-webapp --no-approval
```

- **--schema-only:** Luôn chạy chỉ Technical Data Expert; kết quả ghi vào `<target_project>/analysis/<timestamp>_<slug>.md` và `summary/`.
- Nếu không dùng `--schema-only`, task có từ khóa schema/database design (xem mục 2) vẫn được phân loại **schema_design** và chạy tương tự.

---

## 4. Chỉ định target project (--project / -p)

Mặc định dùng project trong config (`TARGET_PROJECT_PATH`, thường là `./target_projects/sample-webapp`). Để chạy với project khác, truyền **đường dẫn tuyệt đối**:

```bash
python -m src.main --project /đường/dẫn/tới/project --task "Mô tả task"
# hoặc dạng ngắn:
python -m src.main -p /đường/dẫn/tới/project --task "Mô tả task"
```

Ví dụ với gp-admin-service (chạy từ thư mục `ai-springboot-dev-system`, dùng venv):

```bash
./venv/bin/python -m src.main --project /Users/dari/developer/work/gp-admin-service --task "Give insight and suggest improvements" --no-approval
```

Chạy từ thư mục gốc `ai-springboot-dev-system`. Trong log kiểm tra dòng **"Target project (files will be edited here): ..."** để xác nhận đúng project.

---

## 5. Ví dụ

```bash
# Insight — chỉ chạy Task Analysis (mặc định target: target_projects/sample-webapp)
python -m src.main --task "Give insight on the current architecture and suggest improvements"
python -m src.main --task "Learning: how does the sample-webapp security work?"
python -m src.main --task "Analyze only: what dependencies does the project use?"

# Insight với project khác
python -m src.main --project /path/to/your-project --task "Give insight and suggest improvements" --no-approval

# Review only — chạy Analysis + Code Review (trên git diff hiện tại)
python -m src.main --task "Review code in the controller package"
python -m src.main --task "Code review for recent changes"

# Schema design only — chỉ Technical Data Expert (document/database design)
python -m src.main --schema-only --task "Design MongoDB schema for slot game" -p target_projects/sample-webapp --no-approval
python -m src.main --task "Document database design for orders and payments"

# Implementation — chạy full flow
python -m src.main --task "Add GET /api/health endpoint"
python -m src.main --task "Implement user login with JWT"
```

---

## 6. File liên quan

- `src/utils/task_classifier.py` — `classify_task()`, `get_review_context()` (git diff cho review_only).
- `src/workflows/development_crew.py` — gọi `classify_task()` và chạy chỉ các stage tương ứng.

Nếu cần **luôn chạy full flow** (bỏ qua phân loại), có thể thêm option `--full` hoặc config `TASK_CLASSIFIER_ENABLED=false` (chưa có trong code hiện tại — có thể bổ sung sau).
