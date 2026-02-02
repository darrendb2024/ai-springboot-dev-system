# Xác định AutoGen có hoạt động hay không

AutoGen được dùng cho **hai nhóm thảo luận**: Architecture Debate (sau Task Analysis) và Code Review Debate (sau Code Review). Dựa vào các tiêu chí dưới đây để biết AutoGen có chạy hay không.

---

## 1. Cấu hình (config)

| Tiêu chí | Ý nghĩa |
|----------|--------|
| **ENABLE_DISCUSSION=true** | Trong `config/.env` phải là `true`. Nếu `false`, AutoGen **không được khởi tạo** (architecture_debate và code_review_debate = None) → không chạy debate. |
| **Không dùng --no-discussion** | Khi chạy `python -m src.main --task "..."`, không truyền `--no-discussion`. Nếu truyền thì `include_discussion=False` → debate bị bỏ qua dù đã bật trong config. |

**Kết luận:** AutoGen chỉ có thể chạy khi **ENABLE_DISCUSSION=true** và **không có --no-discussion**.

---

## 2. Log khi chạy workflow

Khi workflow chạy, nếu AutoGen **có chạy** bạn sẽ thấy trong log:

- **Stage 1 (Task Analysis):** dòng `Running architecture debate...` → Architecture Debate (AutoGen) đã chạy.
- **Stage 3 (Code Review):** dòng `Running code review debate...` → Code Review Debate (AutoGen) đã chạy.

Nếu **không** thấy hai dòng trên thì một trong hai debate (hoặc cả hai) không chạy.

Ngoài ra, khi khởi tạo discussion groups (nếu ENABLE_DISCUSSION=true), log có dòng từ `base_discussion` / `architecture_debate`: `Architecture Debate group setup complete` (và tương tự cho code review debate khi tới stage đó).

---

## 3. Kết quả workflow (stages)

Trong kết quả workflow (`result["stages"]`):

- **analysis** có key **`architecture_debate`** và value là dict (có `success`, `summary`, …) → Architecture Debate đã chạy và trả về kết quả.
- **review** có key **`code_review_debate`** và value là dict → Code Review Debate đã chạy và trả về kết quả.

Nếu thiếu một trong hai key tương ứng thì debate đó không chạy hoặc không ghi vào result.

---

## 4. File analysis export (target_project/analysis/)

Sau Task Analysis, file MD được ghi vào `<target_project>/analysis/YYYY-MM-DD_...md`.

- Nếu trong file có section ****## Architecture debate (summary)** và có nội dung bên dưới → Architecture Debate (AutoGen) đã chạy và có summary được export.

Nếu không có section này → Architecture Debate không chạy hoặc không có summary (ví dụ do ENABLE_DISCUSSION=false hoặc --no-discussion).

---

## 5. Langfuse / OpenLIT (nếu bật tracing)

Khi Langfuse đã bật (keys đúng, trace gửi lên Cloud):

- **OpenLIT** theo dõi LLM calls và hội thoại AutoGen.
- Trên Langfuse Cloud, trong trace của run bạn có thể thấy **các span/LLM calls** tương ứng với AutoGen (Architecture Debate, Code Review Debate).

Nếu không bật Langfuse thì tiêu chí này không dùng được; khi bật thì đây là bằng chứng trực tiếp AutoGen có gọi LLM.

---

## 6. Hai lý do thường gặp khi đã bật ENABLE_DISCUSSION=true nhưng vẫn không thấy debate

1. **Biến môi trường shell ghi đè**  
   Nếu trong shell bạn đã set `ENABLE_DISCUSSION=false` (hoặc export), giá trị đó có thể được dùng thay vì `config/.env`.  
   **Cách xử lý:** Từ bản cập nhật mới, app load `config/.env` với `override=True`, nên giá trị trong `config/.env` sẽ luôn thắng. Chạy lại task (không cần unset trong shell). Nếu vẫn không thấy debate, chạy `unset ENABLE_DISCUSSION` rồi chạy lại `python -m src.main --task "..."`.

2. **AutoGen chưa cài hoặc init lỗi**  
   Nếu thiếu `pyautogen` hoặc init debate group lỗi, workflow vẫn chạy nhưng debate bị bỏ qua (log sẽ có "AutoGen discussion: failed to initialize" hoặc "Skipping architecture debate: AutoGen not initialized").  
   **Cách xử lý:** Cài đủ dependency và kiểm tra:
   ```bash
   pip install -r requirements.txt   # hoặc pip install pyautogen
   python scripts/check_autogen.py   # phải báo ENABLED và không lỗi init
   ```

---

## 7. Script kiểm tra nhanh

Chạy:

```bash
python scripts/check_autogen.py
```

Script load config giống app (ConfigManager + `config/.env`) và thử tạo ArchitectureDebate. Nó báo:

- AutoGen **được bật** (ENABLE_DISCUSSION=true) và nhắc không dùng `--no-discussion` khi chạy task.
- Hoặc AutoGen **bị tắt** (ENABLE_DISCUSSION=false) và gợi ý đổi thành `true` nếu muốn debate.

Script **không** chạy workflow thật nên không thể xác định debate đã thực sự chạy trong một run cụ thể; để xác định đó phải dựa vào log, result stages và file analysis (các mục 2–4 trên).

---

## 8. Cảnh báo "Model deepseek-chat is not found"

Khi dùng **DeepSeek** (`DEFAULT_LLM_PROVIDER=deepseek`) và **AutoGen** (Architecture/Code Review debate), AutoGen dùng bảng giá nội bộ (`OAI_PRICE1K`) để ước tính cost. Bảng này mặc định chỉ có OpenAI/Azure; không có `deepseek-chat`, nên AutoGen log:

```text
WARNING - Model deepseek-chat is not found. The cost will be 0. ...
```

- **Nguyên nhân:** AutoGen (thư viện) không có `deepseek-chat` trong danh sách model để tính cost.
- **Ảnh hưởng:** Chỉ ảnh hưởng **ước tính cost** (cost = 0); **API vẫn gọi bình thường**, debate vẫn chạy.
- **Cách xử lý:** Từ bản cập nhật mới, khi bạn dùng DeepSeek với AutoGen, app tự đăng ký `deepseek-chat` vào bảng giá AutoGen (trong `base_discussion.py`) nên cảnh báo này sẽ **không còn xuất hiện**. Nếu vẫn thấy, kiểm tra `DEEPSEEK_MODEL_NAME` trong `config/.env` — model name phải trùng với tên đã đăng ký (ví dụ `deepseek-chat`).

---

## Tóm tắt

| Muốn xác định | Cách làm |
|---------------|----------|
| AutoGen **có được bật** trong config không? | Kiểm tra `config/.env`: `ENABLE_DISCUSSION=true`; chạy `python scripts/check_autogen.py` (phải báo ENABLED và không lỗi init). |
| AutoGen **có thực sự chạy** trong lần chạy vừa rồi? | Xem log có `Running architecture debate...` và `Running code review debate...`; nếu thấy `Skipping architecture debate: ...` thì đọc lý do (--no-discussion hoặc AutoGen not initialized). |
| AutoGen có gọi LLM không? | Bật Langfuse và xem trace tương ứng trên Langfuse Cloud. |
