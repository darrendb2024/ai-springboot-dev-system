# Architecture Documentation

This document describes the architecture and design decisions of the AI SpringBoot Development System.

## System Overview

The system uses a multi-agent architecture powered by CrewAI and AutoGen to automate SpringBoot development workflows.

## Core Components

### 1. Orchestration Layer (CrewAI)

**Purpose**: Manages workflow execution and agent coordination

**Key Classes**:
- `DevelopmentCrew`: Main orchestrator for the development workflow
- Coordinates sequential execution of agents
- Manages context passing between stages

**Workflow Stages**:
1. Task Analysis
2. Development
3. Code Review
4. Bug Fixing (conditional)
5. Version Control

### 2. Agent Layer

**Purpose**: Specialized AI agents for specific tasks

**Agents**:

#### Task Analyst Agent
- **Role**: Requirements analysis and clarification
- **Tools**: SpringBootAnalyzer, FileOperations
- **Output**: Structured task breakdown with acceptance criteria

#### Developer Agent
- **Role**: Code implementation
- **Tools**: CodeExecutor, FileOperations, MavenTool, SpringBootAnalyzer
- **Output**: Working code with tests

#### Code Reviewer Agent
- **Role**: Quality assurance and best practices
- **Tools**: FileOperations, SpringBootAnalyzer, CodeExecutor
- **Output**: Review report with issues and recommendations

#### Bug Fixer Agent
- **Role**: Issue resolution and optimization
- **Tools**: CodeExecutor, FileOperations, SpringBootAnalyzer
- **Output**: Fixed code with updated tests

#### Version Control Agent
- **Role**: Git operations management
- **Tools**: GitOperations, FileOperations
- **Output**: Commit preparation and execution

#### Technical Data Expert Agent
- **Role**: MongoDB schema design for slot game systems (reels, symbols, paylines, sessions, RTP, audit)
- **Tools**: SpringBootAnalyzer, FileOperations
- **Output**: Schema design document (collections, document structures, indexes, embedding vs reference)
- **When used**: Automatically run after Task Analysis when the task involves **slot game**, **MongoDB**, or **schema** (keywords: slot, mongo, mongodb, schema, game slot, data model, collection). Output is merged into analysis so the Developer and Architecture Debate can use it.

### 3. Discussion Layer (AutoGen)

**Purpose**: Multi-agent debates for better decision making

**Discussion Groups**:

#### Architecture Debate
- **Participants**: Technical Architect, Backend Specialist, Quality Advocate, Moderator
- **Purpose**: Evaluate architectural approaches
- **Output**: Consensus on design decisions

#### Code Review Debate
- **Participants**: Code Quality Analyst, Security Reviewer, Performance Reviewer, Pragmatic Developer, Moderator
- **Purpose**: Collaborative code review
- **Output**: Prioritized issues and recommendations

### 4. Tools Layer

**Purpose**: Specialized capabilities for agents

**Tools**:

- **SpringBootAnalyzer**: Analyzes project structure, components, dependencies
- **CodeExecutor**: Compiles, tests, and runs code
- **GitOperations**: Manages version control
- **MavenTool**: Handles Maven operations and dependencies
- **FileOperations**: File system operations

Each tool inherits from `BaseDevTool` and implements error handling.

## Data Flow

```
User Input (Task Description)
         ↓
   Task Analyst Agent
         ↓
 [Optional: Architecture Debate]
         ↓
   Human Approval (1)
         ↓
   Developer Agent
         ↓
   Code Reviewer Agent
         ↓
 [Optional: Code Review Debate]
         ↓
   Human Approval (2)
         ↓
 [Conditional: Bug Fixer Agent]
         ↓
   Version Control Agent
         ↓
   Human Approval (3)
         ↓
   Git Commit
```

## Configuration System

### Config Manager

Central configuration management:
- Loads YAML configuration files
- Manages environment variables
- Provides typed configuration objects

### Configuration Files

1. **agents_config.yaml**: Agent definitions and behavior
2. **tasks_config.yaml**: Task templates and descriptions
3. **.env**: Environment variables and API keys

## LLM Integration

### Supported Providers

- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude)

### LLM Configuration

```python
llm_config = LLMConfig(
    provider="openai",
    api_key=os.getenv("OPENAI_API_KEY"),
    model_name="gpt-4-turbo-preview",
    temperature=0.7
)
```

## Human-in-the-Loop

### Approval Points

1. **After Task Analysis**: Review requirements understanding
2. **After Code Review**: Decide whether to proceed with fixes
3. **Before Commit**: Final approval of changes

### Approval Manager

Handles user interaction:
- CLI-based approval (current)
- Web-based approval (planned)
- Timeout handling
- Approval history tracking

## Error Handling

### Tool Level

- Each tool implements safe execution
- Returns structured error responses
- Logs errors for debugging

### Workflow Level

- Catches and handles agent failures
- Provides fallback mechanisms
- Maintains workflow state for recovery

### Logging System

- Structured logging with levels
- Agent action tracking
- Tool execution monitoring
- Human approval logging

## Security Considerations

### Code Execution

- Sandbox mode enabled by default
- Timeout protection
- Resource limits (planned)

### API Keys

- Stored in environment variables
- Never logged or committed
- Separate keys for different environments

### Git Operations

- No force push to main/master
- Human approval required for commits
- Branch protection (configurable)

## Performance Optimization

### Caching

- LLM response caching
- Maven dependency caching
- File system caching

### Parallel Processing

- Multiple agents work simultaneously when possible
- Async I/O for file operations (planned)
- Batch processing for multiple tasks (planned)

## Extensibility

### Adding New Agents

1. Create agent class in `src/agents/`
2. Implement agent interface
3. Add configuration
4. Register with crew

### Adding New Tools

1. Inherit from `BaseDevTool`
2. Implement `_run()` method
3. Add error handling
4. Write tests

### Adding Discussion Groups

1. Inherit from `BaseDiscussionGroup`
2. Define participants
3. Implement discussion logic
4. Configure group chat

## Testing Strategy

### Unit Tests

- Test individual components
- Mock external dependencies
- Fast execution

### Integration Tests

- Test component interactions
- Use test fixtures
- Validate workflows

### End-to-End Tests

- Test complete workflows
- Real SpringBoot projects
- Manual verification required

## Deployment Architecture

### Local Deployment

```
User Machine
├── Python Environment
├── Java/Maven
└── Git
```

### Docker Deployment

```
Docker Containers
├── AI Dev System
│   ├── Python + Dependencies
│   ├── Java + Maven
│   └── Git
├── SpringBoot App (optional)
└── Git Server (optional)
```

### Future: Cloud Deployment

```
Cloud Infrastructure
├── API Gateway
├── Agent Orchestrator
├── Worker Pool
├── Database (state)
└── Object Storage (artifacts)
```

## Design Patterns

### Pattern: Strategy Pattern

Different LLM providers implement common interface:
```python
class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        pass
```

### Pattern: Observer Pattern

Logging system observes agent actions:
```python
logger.agent_action("AgentName", "action", "details")
```

### Pattern: Factory Pattern

Tool creation based on configuration:
```python
def create_tool(tool_type: str) -> BaseTool:
    return tool_factory[tool_type]()
```

## Future Enhancements

### Short Term

- Web UI for approvals
- Enhanced error recovery
- Better caching strategies

### Medium Term

- Multi-project support
- CI/CD integration
- Plugin system

### Long Term

- Support for other frameworks
- Distributed agent execution
- ML-based code quality prediction

## References

- [CrewAI Documentation](https://docs.crewai.com/)
- [AutoGen Documentation](https://microsoft.github.io/autogen/)
- [LangChain Documentation](https://python.langchain.com/)

---

For implementation details, see the source code and inline documentation.
