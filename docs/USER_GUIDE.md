# User Guide

Complete guide to using the AI SpringBoot Development System.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Basic Operations](#basic-operations)
3. [Advanced Features](#advanced-features)
4. [Configuration](#configuration)
5. [Best Practices](#best-practices)
6. [Troubleshooting](#troubleshooting)

## Getting Started

### Installation

See main README.md for installation instructions.

**Chạy với CrewAI + DeepSeek:** Nếu bạn có CrewAI API key và DeepSeek LLM key, làm theo [Start Checklist](START_CHECKLIST.md) để cấu hình `config/.env` (DEFAULT_LLM_PROVIDER=deepseek, DEEPSEEK_API_KEY, CREWAI_API_KEY tùy chọn) rồi start ứng dụng.

### First Run

1. Set up your SpringBoot project:
```bash
# Use the included sample project
cd target_projects/sample-webapp

# Or point to your own project
export TARGET_PROJECT_PATH=/path/to/your/project
```

2. Run your first task:
```bash
python src/main.py --task "Add health check endpoint to the API"
```

3. Review the output and approve at checkpoints.

## Basic Operations

### Creating New Features

The system can create complete features including entities, services, controllers, and tests.

```bash
python src/main.py --task "Create a Blog Post feature with:
- Entity: title, content, author, created_date
- Repository interface
- Service with CRUD operations
- REST Controller with all endpoints
- Unit tests"
```

### Adding Dependencies

```bash
python src/main.py --task "Add Spring Security dependency and basic configuration"
```

### Refactoring Code

```bash
python src/main.py --task "Refactor the UserController to use DTOs instead of entities"
```

### Adding Tests

```bash
python src/main.py --task "Add integration tests for the Product API endpoints"
```

## Advanced Features

### Architecture Debate

Enable AI discussion about architectural decisions:

```bash
python src/main.py \
  --task "Design a caching layer for the application" \
  # Discussion is enabled by default
```

The system will have multiple AI agents debate:
- Technical approaches
- Trade-offs
- Best practices
- Recommendations

To disable:
```bash
python src/main.py --task "..." --no-discussion
```

### Custom Approval Workflow

Control when human approval is required by editing `config/.env`:

```env
# Require approval after task analysis
REQUIRE_HUMAN_APPROVAL_ANALYSIS=true

# Require approval after code review
REQUIRE_HUMAN_APPROVAL_CODE_REVIEW=true

# Require approval before commit
REQUIRE_HUMAN_APPROVAL_COMMIT=true
```

Or disable all approvals:
```bash
python src/main.py --task "..." --no-approval
```

### Working with Existing Projects

Point the system to your existing SpringBoot project:

```bash
python src/main.py \
  --project /path/to/my/springboot/app \
  --task "Add pagination to the User list endpoint"
```

The system will:
1. Analyze your existing code structure
2. Understand your patterns
3. Generate code that matches your style
4. Create a feature branch for changes

## Configuration

### Agent Behavior

Edit `config/agents_config.yaml`:

```yaml
developer:
  role: "Senior Java/SpringBoot Developer"
  goal: "Implement high-quality Java code"
  backstory: "..."
  verbose: true
  max_iterations: 10  # Increase for complex tasks
```

### Task Templates

Edit `config/tasks_config.yaml`:

```yaml
develop_code:
  description: |
    Implement the following: {requirements}
    
    Additional instructions:
    - Follow our coding standards
    - Use Lombok for boilerplate
    - Add JavaDoc comments
```

### LLM Settings

Chọn LLM provider và model (`config/.env`): `openai`, `anthropic`, hoặc `deepseek`.

```env
# DeepSeek (OpenAI-compatible)
DEFAULT_LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=sk-your-key
DEEPSEEK_MODEL_NAME=deepseek-chat

# OpenAI
DEFAULT_LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL_NAME=gpt-4-turbo-preview

# Anthropic
DEFAULT_LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=...
ANTHROPIC_MODEL_NAME=claude-3-opus-20240229
```

Chi tiết: [Start Checklist](START_CHECKLIST.md).

## Best Practices

### 1. Clear Task Descriptions

**Good:**
```bash
python src/main.py --task "Create a User entity with fields:
- username (String, unique, not null)
- email (String, unique, not null, valid email format)
- password (String, encrypted)
- created_at (LocalDateTime)

Add a UserRepository extending JpaRepository.
Add a UserService with methods: createUser, findByUsername, findByEmail.
Add UserController with endpoints: POST /users, GET /users/{username}
Add validation and error handling."
```

**Bad:**
```bash
python src/main.py --task "Add users"
```

### 2. Incremental Changes

Make small, focused changes:

```bash
# Good - one feature at a time
python src/main.py --task "Add email field to User entity"

# Less ideal - too many changes at once
python src/main.py --task "Add email, phone, address, and social media to User"
```

### 3. Review Generated Code

Always review the code before committing:
- Check for security issues
- Verify business logic
- Ensure tests are meaningful
- Validate error handling

### 4. Use Feature Branches

The Version Control agent will help, but you can specify:

```bash
# The system will create a feature branch
python src/main.py --task "Add caching to Product API"
# Approve when prompted to commit to feature branch
```

### 5. Test Thoroughly

After AI generates code:

```bash
cd target_projects/your-project
mvn test
mvn spring-boot:run
# Manually test the endpoints
```

## Troubleshooting

### Common Issues

#### 1. "No API key found"

```bash
# Solution: Set your API key in config/.env
OPENAI_API_KEY=your-key-here
```

#### 2. "Maven not found"

```bash
# Install Maven
# macOS
brew install maven

# Linux
sudo apt-get install maven

# Or set MAVEN_HOME
export MAVEN_HOME=/path/to/maven
```

#### 3. "Git operation failed"

```bash
# Ensure git is configured
git config --global user.name "Your Name"
git config --global user.email "your@email.com"

# Check if directory is a git repo
cd target_projects/your-project
git status
```

#### 4. "Compilation failed"

The system will try to fix compilation errors automatically. If it fails:

```bash
# Check the error in logs
cat logs/ai-dev-system.log

# Manually fix and re-run
cd target_projects/your-project
mvn compile
```

#### 5. "Tests failed"

```bash
# Review test failures
mvn test

# Fix manually or ask AI to fix
python src/main.py --task "Fix the failing tests in UserServiceTest"
```

### Getting Help

1. Check logs: `logs/ai-dev-system.log`
2. Run with debug logging: Set `LOG_LEVEL=DEBUG` in `.env`
3. Review the generated code in your project
4. Check GitHub Issues for similar problems

### Performance Tips

1. **Use caching**: Set `CACHE_ENABLED=true` in config
2. **Disable discussions for simple tasks**: Use `--no-discussion`
3. **Reduce agent iterations**: Lower `MAX_ITERATIONS` in config
4. **Use faster models for simple tasks**: Switch to GPT-3.5-turbo

## Examples

### Example 1: Complete CRUD API

```bash
python src/main.py --task "Create a complete Product CRUD API with:

Entity (Product):
- id (Long)
- name (String, not null)
- description (String)
- price (BigDecimal)
- stock (Integer)

Repository (ProductRepository):
- Extends JpaRepository
- Custom query: findByPriceGreaterThan

Service (ProductService):
- createProduct
- updateProduct
- deleteProduct
- getProductById
- getAllProducts
- searchByPrice

Controller (ProductController):
- POST /api/products
- GET /api/products
- GET /api/products/{id}
- PUT /api/products/{id}
- DELETE /api/products/{id}

Include:
- DTO classes
- Validation (@Valid, @NotNull, etc.)
- Exception handling
- Unit tests
- Integration tests"
```

### Example 2: Add Security

```bash
python src/main.py --task "Add JWT authentication:

1. Add Spring Security dependencies
2. Create User entity with username/password
3. Create UserDetailsService implementation
4. Create JwtTokenProvider for token generation
5. Create JwtAuthenticationFilter
6. Configure SecurityConfig:
   - Allow /api/auth/** endpoints
   - Require authentication for all other /api/** endpoints
7. Create AuthController with /api/auth/login and /api/auth/register
8. Add tests for authentication"
```

### Example 3: Database Migration

```bash
python src/main.py --task "Add Flyway migration for adding email verification:

1. Add Flyway dependency
2. Create migration V2__add_email_verification.sql:
   - Add email_verified column to users table
   - Add verification_token column
   - Add token_expiry column
3. Update User entity with new fields
4. Create email verification service
5. Add verification endpoint to AuthController"
```

## Next Steps

- Read [ARCHITECTURE.md](ARCHITECTURE.md) to understand the system design
- See [API.md](API.md) for programmatic usage
- Check [CONTRIBUTING.md](../CONTRIBUTING.md) to contribute to the project
