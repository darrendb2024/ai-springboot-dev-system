# Hướng dẫn sử dụng AI SpringBoot Dev System

Hệ thống AI tự động phát triển ứng dụng Spring Boot (CrewAI + AutoGen). Mặc định làm việc với project `target_projects/sample-webapp`.

## 1. Chuẩn bị

```bash
cd ai-springboot-dev-system

# Tạo venv và cài đặt
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Cấu hình API key (bắt buộc)
cp config/.env.example config/.env
# Sửa config/.env: thêm OPENAI_API_KEY hoặc DEEPSEEK_API_KEY, DEFAULT_LLM_PROVIDER
```

## 2. Chạy task với sample-webapp (mặc định)

**Bắt buộc dùng Python trong venv** (nếu không sẽ lỗi `ModuleNotFoundError: No module named 'crewai'`):

```bash
# Cách 1: Kích hoạt venv rồi chạy
source venv/bin/activate   # Windows: venv\Scripts\activate
python -m src.main --task "..." --no-approval

# Cách 2: Gọi thẳng Python của venv (không cần activate)
./venv/bin/python -m src.main --task "..." --no-approval
```

**Task đơn giản:**

```bash
./venv/bin/python -m src.main --task "Add GET /api/ping returning pong"
```

**Chạy không cần approve (phù hợp demo/CI):**

```bash
./venv/bin/python -m src.main --task "Add GET /api/ping returning pong" --no-approval
```

**Ví dụ task khác:**

```bash
# Thêm endpoint trạng thái
./venv/bin/python -m src.main --task "Add a status endpoint that returns application uptime" --no-approval

# Thêm CRUD
./venv/bin/python -m src.main --task "Create a Product entity with name and price, add CRUD REST API" --no-approval

# Thêm test
./venv/bin/python -m src.main --task "Add integration tests for the Hello endpoint" --no-approval
```

## 3. Chỉ định project khác (--project)

Để sửa code ở project **ngoài** sample-webapp, dùng `--project` với **đường dẫn tuyệt đối**:

```bash
./venv/bin/python -m src.main \
  --project /Users/dari/developer/work/gp-admin-service \
  --task "Mô tả task của bạn"
```

Chạy từ thư mục gốc `ai-springboot-dev-system`. Trong log kiểm tra dòng **"Target project (files will be edited here): ..."** để xác nhận đúng thư mục.

## 4. Script demo nhanh

```bash
./scripts/run_demo.sh
# Hoặc với task tùy chọn:
./scripts/run_demo.sh "Add GET /api/health returning OK"
```

Script tự tạo venv, cài dependency và chạy với `--no-approval`.

## 5. Các tùy chọn thường dùng

| Option           | Mô tả                          |
|------------------|---------------------------------|
| `--task "..."`   | Mô tả task (bắt buộc)           |
| `--project PATH` | Đường dẫn project Spring Boot   |
| `--no-approval`  | Bỏ qua hỏi approve (yes/no)     |
| `--no-discussion`| Tắt AutoGen discussion         |
| `--no-auto-fix`  | Không tự sửa lỗi sau review     |
| `--config-dir D`  | Thư mục config (chứa .env)     |

## 6. Kiểm tra kết quả trên sample-webapp

Sau khi chạy task:

```bash
cd target_projects/sample-webapp
mvn compile
# Xem code mới, ví dụ:
cat src/main/java/com/example/demo/controller/*.java
git status
git log
```

## 7. Xử lý lỗi nhanh

- **"No module named 'crewai'"** → `pip install -r requirements.txt`
- **"API key not set"** → Kiểm tra `config/.env`, có key tương ứng `DEFAULT_LLM_PROVIDER`
- **"Project path does not exist"** → Dùng `--project` với đường dẫn tuyệt đối, đúng thư mục gốc project
- **Cache lỗi** → `rm -rf .cache/` rồi chạy lại

Chi tiết: [TROUBLESHOOTING.md](TROUBLESHOOTING.md), [QUICKSTART.md](../QUICKSTART.md).
