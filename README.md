# AI SpringBoot Development System

An advanced multi-agent AI system that automates SpringBoot web application development using CrewAI and AutoGen.

## Features

- **Multi-Agent Architecture**: 5 specialized AI agents working collaboratively
  - Task Analyst: Analyzes and clarifies requirements
  - Developer: Implements code following best practices
  - Code Reviewer: Reviews code quality and security
  - Bug Fixer: Fixes issues and optimizes code
  - Version Control: Manages Git operations

- **Discussion Groups**: AutoGen-powered debate and collaboration
  - Architecture Debate: Multiple AI perspectives on design decisions
  - Code Review Debate: Collaborative code quality discussions

- **Human-in-the-Loop**: Approval checkpoints for critical decisions
  - Task analysis approval
  - Code review approval
  - Commit approval

- **Complete Workflow Automation**: End-to-end development process
  - Requirements analysis → Implementation → Review → Fix → Commit

- **SpringBoot Focused**: Specialized for Java/SpringBoot development
  - Maven/Gradle support
  - JPA/Hibernate patterns
  - REST API best practices
  - Security considerations

## Quick Start

### Prerequisites

- Python 3.11+
- Java 17+
- Maven 3.6+ or Gradle 7+
- Git
- OpenAI API key or Anthropic API key

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-springboot-dev-system
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment:
```bash
cp config/.env.example config/.env
# Edit config/.env and add your API keys
```

### Basic Usage

Run a development task:

```bash
python src/main.py --task "Create a REST API for User management with CRUD operations"
```

With options:

```bash
python src/main.py \
  --task "Add authentication to the User API" \
  --project ./target_projects/my-springboot-app \
  --no-discussion \
  --no-auto-fix
```

## Architecture

The system is built on three main layers:

1. **Orchestration Layer (CrewAI)**: Manages workflow and agent coordination
2. **Agent Layer**: 5 specialized agents with specific roles
3. **Discussion Layer (AutoGen)**: Multi-agent conversations for decision making

```
┌─────────────────────────────────────────────┐
│        Orchestration Layer (CrewAI)         │
│              Development Crew                │
└─────────────────┬───────────────────────────┘
                  │
      ┌───────────┴───────────┐
      │                       │
┌─────▼──────┐        ┌──────▼────────┐
│   Agents   │        │  Discussion   │
│  Layer     │◄──────►│  Layer        │
│            │        │  (AutoGen)    │
│  5 Agents  │        │  2 Groups     │
└─────┬──────┘        └───────────────┘
      │
┌─────▼────────────────────────────────┐
│     Tools & Services Layer            │
│  • SpringBoot Analyzer                │
│  • Code Executor                      │
│  • Git Operations                     │
│  • Maven Tool                         │
│  • File Operations                    │
└───────────────────────────────────────┘
```

## Workflow

1. **Task Analysis**: 
   - Parse requirements
   - Analyze technical approach
   - Optional: Architecture debate
   - Human approval checkpoint

2. **Development**:
   - Generate code
   - Create tests
   - Run compilation

3. **Code Review**:
   - Static analysis
   - Security scan
   - Best practices check
   - Optional: Review debate
   - Human approval checkpoint

4. **Bug Fixing** (if needed):
   - Apply fixes
   - Re-run tests
   - Verify corrections

5. **Version Control**:
   - Prepare commit
   - Generate commit message
   - Human approval checkpoint
   - Execute commit

## Configuration

### LLM Provider

Edit `config/.env`:

```env
# OpenAI
OPENAI_API_KEY=your-key-here
OPENAI_MODEL_NAME=gpt-4-turbo-preview
DEFAULT_LLM_PROVIDER=openai

# Or Anthropic
ANTHROPIC_API_KEY=your-key-here
ANTHROPIC_MODEL_NAME=claude-3-opus-20240229
DEFAULT_LLM_PROVIDER=anthropic
```

### Agent Configuration

Edit `config/agents_config.yaml` to customize agent behavior.

### Task Configuration

Edit `config/tasks_config.yaml` to customize task templates.

## Docker Deployment

### Quick Start with Docker

```bash
cd docker
cp .env.example .env
# Edit .env with your API keys

docker-compose up -d
docker-compose exec ai-dev-system bash
```

### Run a Task in Docker

```bash
docker-compose exec ai-dev-system \
  python -m src.main --task "Your task here"
```

See `docker/README.md` for detailed Docker documentation.

## Testing

Run tests:

```bash
# All tests
pytest

# Specific test file
pytest tests/test_tools.py

# With coverage
pytest --cov=src --cov-report=html
```

## Project Structure

```
ai-springboot-dev-system/
├── src/
│   ├── agents/              # CrewAI agents
│   ├── autogen_groups/      # AutoGen discussion groups
│   ├── tools/               # Custom tools
│   ├── workflows/           # CrewAI workflows
│   ├── utils/               # Utilities
│   └── main.py              # Entry point
├── config/
│   ├── agents_config.yaml   # Agent configurations
│   ├── tasks_config.yaml    # Task templates
│   └── .env                 # Environment variables
├── target_projects/         # SpringBoot projects
│   └── sample-webapp/       # Sample project
├── docker/                  # Docker files
├── tests/                   # Test suite
└── docs/                    # Documentation
```

## Documentation

- [Architecture Guide](docs/ARCHITECTURE.md)
- [User Guide](docs/USER_GUIDE.md)
- [Contributing](CONTRIBUTING.md)
- [API Reference](docs/API.md)

## Use Cases

### 1. Creating New Features

```bash
python src/main.py --task "Create a Product entity with name, price, and description"
```

### 2. Adding Tests

```bash
python src/main.py --task "Add integration tests for the User controller"
```

### 3. Refactoring

```bash
python src/main.py --task "Refactor UserService to use repository pattern"
```

### 4. Adding Security

```bash
python src/main.py --task "Add JWT authentication to all API endpoints"
```

## Limitations

- Currently supports Maven and Gradle build tools
- Focused on SpringBoot 2.x and 3.x
- Requires Java 11 or higher
- LLM API costs apply based on usage
- Human approval may interrupt workflow

## Roadmap

- [ ] Support for other frameworks (Node.js, Python/FastAPI)
- [ ] Web UI for easier interaction
- [ ] Integration with CI/CD pipelines
- [ ] Advanced code refactoring capabilities
- [ ] Multi-project support
- [ ] Kubernetes deployment support

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

[MIT License](LICENSE)

## Support

- Documentation: See `docs/` directory
- Issues: GitHub Issues
- Discussions: GitHub Discussions

## Acknowledgments

- Built with [CrewAI](https://www.crewai.com/)
- Powered by [AutoGen](https://microsoft.github.io/autogen/)
- Uses [LangChain](https://www.langchain.com/)

---

**Note**: This system uses AI to generate code. Always review generated code before committing to production.
