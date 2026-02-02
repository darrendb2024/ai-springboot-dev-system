# Quick Start Guide

Get started with the AI SpringBoot Development System in 5 minutes!

## Prerequisites Check

```bash
# Check Python version (need 3.11+)
python --version

# Check Java version (need 17+)
java -version

# Check Maven
mvn -version

# Check Git
git --version
```

## Installation Steps

### 1. Setup Python Environment

```bash
cd ai-springboot-dev-system
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**CrewAI & AutoGen:** Để cài và kiểm tra riêng CrewAI + AutoGen:

```bash
./scripts/install_and_check.sh   # cài đặt + chạy kiểm tra
# hoặc
pip install "crewai>=0.28.0" "crewai-tools>=0.4.0" "pyautogen>=0.2.0"
python scripts/check_install.py
```

Chi tiết: [docs/INSTALL_CREW_AUTOGEN.md](docs/INSTALL_CREW_AUTOGEN.md).

### 2. Configure API Keys

```bash
cp config/.env.example config/.env
```

Edit `config/.env` and add your API key:

```env
# DeepSeek (OpenAI-compatible)
DEFAULT_LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=sk-your-key-here

# OR OpenAI
OPENAI_API_KEY=sk-your-key-here
DEFAULT_LLM_PROVIDER=openai

# OR Anthropic
ANTHROPIC_API_KEY=your-key-here
DEFAULT_LLM_PROVIDER=anthropic
```

**CrewAI + DeepSeek:** Xem [docs/START_CHECKLIST.md](docs/START_CHECKLIST.md) để cấu hình và start với CrewAI API key + DeepSeek key.

### 3. Test the Installation

```bash
python src/main.py --help
```

You should see the help message.

## Your First Task

### Run with Sample Project

```bash
python src/main.py --task "Add a GET /api/hello endpoint that returns 'Hello from AI!'"
```

The system will:
1. Analyze the requirement
2. Generate code
3. Review the code
4. Ask for your approval at checkpoints
5. Commit the changes

### Check the Result

```bash
cd target_projects/sample-webapp
cat src/main/java/com/example/demo/controller/HelloController.java
git log
```

### Chỉnh project bên ngoài (vd. gp-admin-service)

**Mặc định** hệ thống chỉ sửa code trong `./target_projects/sample-webapp` (trong repo ai-springboot-dev-system). Nếu bạn muốn sửa project ở thư mục khác (ví dụ `gp-admin-service`):

1. **Bắt buộc** truyền `--project` với **đường dẫn tuyệt đối** tới thư mục gốc project:
   ```bash
   python src/main.py --project /Users/dari/developer/work/gp-admin-service --task "Mô tả task..."
   ```
2. Chạy lệnh từ thư mục `ai-springboot-dev-system`.
3. Trong log, kiểm tra dòng **"Target project (files will be edited here): ..."** để xác nhận đúng thư mục sẽ bị sửa.

Nếu không truyền `--project` (hoặc dùng config mặc định), file được chỉnh nằm trong `target_projects/sample-webapp`, không phải project bên ngoài.

## Docker Quick Start

If you prefer Docker:

```bash
cd docker
cp .env.example .env
# Edit .env with your API key
docker-compose up -d
docker-compose exec ai-dev-system bash

# Inside container
python -m src.main --task "Your task here"
```

## Example Tasks to Try

### 1. Simple Feature
```bash
python src/main.py --task "Add a status endpoint that returns application uptime"
```

### 2. CRUD Operations
```bash
python src/main.py --task "Create a Product entity with name and price, add CRUD operations"
```

### 3. Add Tests
```bash
python src/main.py --task "Add integration tests for the Hello endpoint"
```

## Understanding the Output

The system will show you:

1. **Task Analysis**: How it understands your request
2. **Code Generation**: The code being created
3. **Code Review**: Quality and security checks
4. **Approval Points**: When you need to approve

At each approval point, type `yes` or `no`.

## Next Steps

- Read [USER_GUIDE.md](docs/USER_GUIDE.md) for detailed usage
- Explore [ARCHITECTURE.md](docs/ARCHITECTURE.md) to understand the system
- See [MAX_ITERATIONS_TUNING.md](docs/MAX_ITERATIONS_TUNING.md) to optimize performance
- Check [OPTIMIZATION_SUMMARY.md](docs/OPTIMIZATION_SUMMARY.md) for all optimizations
- Review [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) if issues occur
- Try more complex tasks
- Integrate with your own SpringBoot project

## Troubleshooting

### Common Issues

See [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) for comprehensive troubleshooting guide.

**Quick fixes:**

#### "No module named 'crewai'"
```bash
pip install -r requirements.txt
```

#### "OpenAI API key not set"
```bash
# Make sure config/.env has your API key
cat config/.env | grep OPENAI_API_KEY
```

#### "CrewAI EventsBus Warning"
```
[CrewAIEventsBus] Warning: Ending event 'tool_usage_finished'...
```
**Harmless warning** - automatically suppressed. Tools vẫn chạy bình thường.

#### "Agent reaches max_iterations"
**Adaptive iterations** tự động điều chỉnh. Nếu vẫn thiếu, check `ENABLE_ADAPTIVE_ITERATIONS=true` trong `.env`.

#### "Project not found"
```bash
# Use absolute path
python src/main.py --project /Users/dari/developer/work/gp-admin-service --task "..."
```

#### "Cache issues"
```bash
# Clear cache and retry
rm -rf .cache/
```

## Getting Help

- Check [README.md](README.md) for overview
- See [USER_GUIDE.md](docs/USER_GUIDE.md) for detailed guide
- Read [FAQ](docs/FAQ.md) for common questions
- Open an issue on GitHub

## What's Next?

Once you're comfortable:

1. **Use with your project**:
```bash
python src/main.py --project /path/to/your/project --task "..."
```

2. **Enable discussions** for better decisions:
```bash
python src/main.py --task "..." 
# Discussions enabled by default
```

3. **Customize agents**:
Edit `config/agents_config.yaml` and `config/tasks_config.yaml`

4. **Deploy with Docker**:
See `docker/README.md`

---

**Tip**: Start with small, clear tasks. The AI works best with specific, detailed requirements.

Happy coding with AI! 🚀
