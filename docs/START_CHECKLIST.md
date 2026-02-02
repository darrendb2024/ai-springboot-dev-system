# Start Checklist — Chạy ứng dụng với CrewAI + DeepSeek

Checklist để **start** AI SpringBoot Development System khi bạn có **CrewAI API key** và **DeepSeek LLM API key**.

---

## 1. Keys bạn đang có

| Key | Dùng cho | Bắt buộc để chạy app? |
|-----|----------|------------------------|
| **CrewAI API key (PAT)** | CrewAI Platform: tracing, deploy AMP, Tool Repository | **Không** — app chạy local, agents gọi LLM trực tiếp |
| **DeepSeek API key** | LLM cho các agent (phân tích, code, review, …) | **Có** — bắt buộc |

**Kết luận:** Để chạy app, bạn **chỉ cần DeepSeek API key**. CrewAI API key tùy chọn (cho tracing / deploy sau này).

---

## 2. Checklist trước khi start

### 2.1 Môi trường

- [ ] Python **3.10 – 3.13** (`python --version`)
- [ ] Java **17+** (cho sample SpringBoot)
- [ ] Maven hoặc Gradle
- [ ] Git

### 2.2 Cài đặt CrewAI & AutoGen

```bash
cd ai-springboot-dev-system
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Hoặc:

```bash
./scripts/install_and_check.sh
```

- [ ] Chạy `python scripts/check_install.py` — CrewAI, crewai-tools, AutoGen đều **OK**.

### 2.3 Cấu hình `.env`

```bash
cp config/.env.example config/.env
```

Chỉnh `config/.env`:

```env
# LLM: dùng DeepSeek cho agents
DEFAULT_LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=sk-xxxx   # DeepSeek API key của bạn
DEEPSEEK_MODEL_NAME=deepseek-chat

# CrewAI Platform (tùy chọn)
CREWAI_API_KEY=pat_xxxx    # CrewAI PAT nếu dùng tracing/deploy
```

- [ ] `DEFAULT_LLM_PROVIDER=deepseek`
- [ ] `DEEPSEEK_API_KEY` đã điền đúng
- [ ] (Tùy chọn) `CREWAI_API_KEY` nếu dùng CrewAI Platform

### 2.4 Project mục tiêu

- [ ] Có thư mục SpringBoot để làm việc (ví dụ `target_projects/sample-webapp`).
- [ ] Trong `config/.env`: `TARGET_PROJECT_PATH=./target_projects/sample-webapp` (hoặc đường dẫn project của bạn).

### 2.5 (Tùy chọn) Tắt human approval khi test nhanh

Trong `config/.env`:

```env
REQUIRE_HUMAN_APPROVAL_ANALYSIS=false
REQUIRE_HUMAN_APPROVAL_CODE_REVIEW=false
REQUIRE_HUMAN_APPROVAL_COMMIT=false
```

Hoặc chạy với `--no-approval` (xem bước 3).

---

## 3. Chạy thử

### 3.1 Test cấu hình

```bash
source venv/bin/activate
python src/main.py --help
```

- [ ] In ra help, không lỗi import/config.

### 3.2 Chạy task đơn giản (không human approval)

```bash
python src/main.py --task "Add GET /api/ping returning pong" --no-approval
```

- [ ] Chạy qua các stage (analysis → development → review → …), không crash do thiếu key.

### 3.3 Chạy có human approval

```bash
python src/main.py --task "Add GET /api/health returning status"
```

- [ ] Ở từng checkpoint (sau analysis, sau review, trước commit) bạn có thể approve/reject.

---

## 4. Các lỗi thường gặp

### `DeepSeek API key not set`

- Kiểm tra `config/.env` có `DEEPSEEK_API_KEY=...` và `DEFAULT_LLM_PROVIDER=deepseek`.
- Chạy từ **project root** (thư mục chứa `src/`, `config/`).

### `No module named 'crewai'` / `autogen`

- `pip install -r requirements.txt` trong `venv`.
- Chạy `python scripts/check_install.py`.

### `Project path does not exist`

- Đặt `TARGET_PROJECT_PATH` trong `config/.env` trỏ tới thư mục SpringBoot có sẵn.
- Hoặc dùng sample: `TARGET_PROJECT_PATH=./target_projects/sample-webapp`.

### `Maven not found` / build Java lỗi

- Cài Maven, đặt `MAVEN_HOME` (và `JAVA_HOME`) nếu cần.
- Hoặc tắt bước build trong workflow (tùy cách bạn đã cấu hình).

---

## 5. Tóm tắt nhanh

1. **Cài:** `pip install -r requirements.txt` trong `venv` → `python scripts/check_install.py` OK.
2. **Config:** `cp config/.env.example config/.env` → set `DEFAULT_LLM_PROVIDER=deepseek`, `DEEPSEEK_API_KEY`, (optionally) `CREWAI_API_KEY`.
3. **Chạy:** `python src/main.py --task "..."` (thêm `--no-approval` nếu muốn bỏ approval).

Sau khi làm đủ các bước trên, bạn có thể **start** ứng dụng với CrewAI + DeepSeek. CrewAI API key chỉ cần khi dùng Platform (tracing, deploy).
