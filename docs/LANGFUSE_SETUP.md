# Langfuse + CrewAI + AutoGen

Ghi lại toàn bộ lịch sử (CrewAI) và theo dõi hội thoại agent (AutoGen) qua Langfuse.

---

## 1. Bật Langfuse (enable)

Chạy script hỗ trợ (từ thư mục gốc repo):

```bash
cd ai-springboot-dev-system
python scripts/enable_langfuse.py
```

- Script sẽ hướng dẫn lấy API keys từ [Langfuse Cloud](https://cloud.langfuse.com) và có thể nhập trực tiếp (paste Public Key + Secret Key khi được hỏi).
- Nếu đã set sẵn biến môi trường: `LANGFUSE_PUBLIC_KEY=pk-lf-xxx LANGFUSE_SECRET_KEY=sk-lf-xxx python scripts/enable_langfuse.py`
- Sau khi cấu hình xong, kiểm tra: `python scripts/check_langfuse.py` → phải thấy **Langfuse: OK**.

---

## 2. Cấu hình thủ công (nếu không dùng script)

**Không lưu API key trong code.** Chỉ dùng biến môi trường (`.env`).

1. Copy `config/.env.example` → `config/.env` (nếu chưa có).
2. Thêm / sửa trong `config/.env`:

```bash
# Langfuse (lấy tại https://cloud.langfuse.com → Project Settings)
LANGFUSE_SECRET_KEY=sk-lf-your-secret
LANGFUSE_PUBLIC_KEY=pk-lf-your-public
LANGFUSE_BASE_URL=https://cloud.langfuse.com
```

3. Bật tracing: `ENABLE_TRACING=true` (mặc định).

---

## 3. CrewAI → Langfuse

- **OpenInference** `CrewAIInstrumentor`: tự động ghi trace CrewAI (agents, tasks, LLM calls) → Langfuse.
- Workflow chạy trong span `ai-dev-workflow`; kết thúc gọi `langfuse.flush()`.

---

## 4. AutoGen → Langfuse (Monitoring)

- **OpenLIT**: theo dõi LLM calls và hội thoại agent (Architecture Debate, Code Review Debate) → Langfuse.
- Dùng OTLP exporter trỏ tới Langfuse (`LANGFUSE_BASE_URL/api/public/otel` + Basic auth từ keys).

---

## 5. Kiểm tra Langfuse có chạy không

Chạy script kiểm tra (không cần chạy full workflow):

```bash
python scripts/check_langfuse.py
```

- **`Langfuse: OK — reachable and authenticated`** → Langfuse đã cấu hình đúng, trace sẽ gửi lên Cloud.
- **`Langfuse: DISABLED`** hoặc **`AUTH FAILED`** → Kiểm tra `config/.env` (LANGFUSE_SECRET_KEY, LANGFUSE_PUBLIC_KEY) và mạng.

Khi chạy `python -m src.main --task "..."`, xem log đầu run: nếu thấy **"Observability: Langfuse ... enabled"** thì Langfuse đang bật; nếu thấy **"Langfuse disabled"** thì trace không gửi.

---

## 6. Chạy

```bash
python -m src.main --task "Add GET /api/ping" [--no-approval] [--no-discussion]
```

Sau khi chạy, mở [Langfuse](https://cloud.langfuse.com) → Traces để xem:

- CrewAI: workflow, từng agent, task, LLM calls.
- AutoGen: các cuộc tranh luận (architecture, code review), LLM usage.

---

## 7. Không thấy trace trên Langfuse Cloud?

Kiểm tra lần lượt:

1. **Keys trong `config/.env`**
   - Đặt **đúng** `LANGFUSE_SECRET_KEY` và `LANGFUSE_PUBLIC_KEY` lấy từ [Langfuse Cloud](https://cloud.langfuse.com) → Project → **Settings** → **API Keys** (tạo key nếu chưa có).
   - Không dùng giá trị mẫu `pk-lf-your-public` / `sk-lf-your-secret` — nếu vẫn dùng, trace sẽ không bật.

2. **Log khi chạy**
   - Nếu thấy: `Observability: Langfuse (CrewAI) + OpenLIT (AutoGen) enabled — traces will appear on Langfuse Cloud` → Langfuse đã bật.
   - Nếu thấy: `Langfuse disabled: ...` → đọc message (thiếu key, key placeholder, hoặc auth_check failed) và sửa `config/.env`.

3. **Thoát process bình thường**
   - Trace được gửi khi gọi `flush_langfuse()` trong `finally`. Tránh kill process (Ctrl+C nhiều lần hoặc kill -9) trước khi workflow kết thúc; để process thoát tự nhiên thì flush mới chạy đủ.

4. **Trên Langfuse Cloud**
   - Vào project đúng (key thuộc project nào thì trace vào project đó).
   - Mở **Traces**; có thể delay vài giây sau khi run xong.

5. **ENABLE_TRACING**
   - Trong `config/.env` phải có `ENABLE_TRACING=true` (mặc định là true).

---

## 8. Cảnh báo có thể gặp

- **"Overriding of current TracerProvider is not allowed"**: do OpenLIT / OpenInference khi đã có TracerProvider toàn cục. Có thể bỏ qua, tracing vẫn gửi về Langfuse.
- **"DependencyConflict: ag2"**: OpenLIT có thể yêu cầu `ag2`; không chặn init nếu thiếu.

---

## 9. File liên quan

- `scripts/enable_langfuse.py` — script bật Langfuse (hướng dẫn + nhập keys).
- `scripts/check_langfuse.py` — kiểm tra Langfuse có reachable không.
- `src/utils/observability.py` — init Langfuse, CrewAI instrumentation, OpenLIT.
- `src/main.py` — gọi `init_observability`, wrap workflow span, `flush_langfuse`.
- `config/.env` — `LANGFUSE_*` (không commit file chứa key thật).
