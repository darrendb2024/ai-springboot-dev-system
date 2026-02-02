# Cài đặt CrewAI và AutoGen

Hướng dẫn cài đặt **CrewAI** và **AutoGen (autogen-agentchat)** cho AI SpringBoot Development System.

## Yêu cầu

- Python **3.10 – 3.13** (CrewAI không hỗ trợ 3.14)
- `pip` hoặc `uv`

## Bước 1: Virtual environment

```bash
cd ai-springboot-dev-system
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

Nếu dùng **pyenv**:

```bash
pyenv local 3.11.14   # hoặc 3.12.x
python -m venv venv
source venv/bin/activate
```

## Bước 2: Cài CrewAI và AutoGen

```bash
pip install "crewai>=0.28.0" "crewai-tools>=0.4.0" "autogen-agentchat>=0.2,<0.4"
```

Hoặc từ `requirements.txt`:

```bash
pip install -r requirements.txt
```

## Bước 3: Kiểm tra cài đặt

```bash
python scripts/check_install.py
```

Kết quả mong muốn:

- `[1] CrewAI` — OK (pip + import)
- `[2] crewai-tools` — OK (pip + BaseTool)
- `[3] AutoGen (autogen-agentchat)` — OK (pip + import autogen)
- `[4] CrewAI CLI` — OK hoặc SKIP (tùy chọn)

## Kiểm tra nhanh bằng Python

```bash
python -c "
import crewai
print('crewai:', crewai.__version__ if hasattr(crewai, '__version__') else 'OK')
from crewai_tools import BaseTool
print('crewai_tools.BaseTool: OK')
import autogen
print('autogen: OK')
"
```

## AutoGen có đang chạy trong workflow?

Cài đặt autogen-agentchat chỉ đảm bảo **thư viện** có sẵn. Để **AutoGen discussion** (Architecture Debate, Code Review Debate) thực sự chạy khi làm task:

- Trong `config/.env`: `ENABLE_DISCUSSION=true`
- Khi chạy task: không dùng `--no-discussion`

Kiểm tra nhanh: `python scripts/check_autogen.py`. Chi tiết tiêu chí xác định AutoGen có hoạt động: [AUTOGEN_VERIFY.md](AUTOGEN_VERIFY.md).

## CrewAI CLI (tùy chọn)

Cài qua **uv**:

```bash
uv tool install crewai
crewai version
```

Hoặc dùng module:

```bash
python -m crewai version
```

## Xử lý lỗi thường gặp

### `No module named 'crewai'` / `crewai_tools` / `autogen`

- Đảm bảo đã `source venv/bin/activate`.
- Chạy lại: `pip install "crewai>=0.28.0" "crewai-tools>=0.4.0" "autogen-agentchat>=0.2,<0.4"`.

### `No matching distribution found for crewai`

- Kiểm tra Python: `python --version` (3.10–3.13).
- Nâng cấp pip: `pip install --upgrade pip`.
- Thử index khác: `pip install crewai -i https://pypi.org/simple/`.

### Lỗi với `crewai-tools` (BaseTool)

- Cài đúng phiên bản: `pip install "crewai-tools>=0.4.0"`.
- Tham khảo [CrewAI Create Custom Tools](https://docs.crewai.com/en/learn/create-custom-tools).

### AutoGen / `No module named 'autogen'`

- Code dùng AutoGen v0.2 API (`from autogen import AssistantAgent, ...`). Cài **autogen-agentchat 0.2.x** (không dùng pyautogen 0.10+):  
  `pip install "autogen-agentchat>=0.2,<0.4"`.
- Xem [AutoGen Getting Started](https://microsoft.github.io/autogen/0.2/docs/Getting-Started).

## Sau khi cài xong

1. Cấu hình `.env`: `cp config/.env.example config/.env` và thêm API keys (OpenAI/Anthropic).
2. Chạy thử: `python src/main.py --task "Add GET /api/ping" --no-approval`.
