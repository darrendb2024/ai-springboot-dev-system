# Docker Deployment Guide

This directory contains Docker configuration files for the AI SpringBoot Development System.

## Quick Start

### 1. Setup Environment

Copy the environment file and add your API keys:

```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY or ANTHROPIC_API_KEY
```

### 2. Build and Run

```bash
# Build and start the containers
docker-compose up -d

# View logs
docker-compose logs -f ai-dev-system

# Access the AI dev system container
docker-compose exec ai-dev-system bash
```

### 3. Run a Development Task

Inside the container:

```bash
python -m src.main --task "Create a User entity with CRUD operations"
```

## Container Services

### ai-dev-system
The main AI development system with Python, CrewAI, AutoGen, Java, and Maven.

**Ports:**
- 9090: Metrics/monitoring

**Volumes:**
- `src/`: Application source code (hot-reload)
- `config/`: Configuration files
- `target_projects/`: SpringBoot projects to work on
- `logs/`: Application logs
- `workspace/`: Temporary workspace

### sample-webapp
Sample SpringBoot application for testing.

**Ports:**
- 8080: SpringBoot application

**Access:**
- http://localhost:8080/api/hello
- http://localhost:8080/h2-console

### gitea (optional)
Self-hosted Git server for testing Git operations.

**Ports:**
- 3000: Web UI
- 2222: SSH

**Enable:**
```bash
docker-compose --profile with-git-server up -d
```

### postgres (optional)
PostgreSQL database for SpringBoot projects.

**Ports:**
- 5432: PostgreSQL

**Enable:**
```bash
docker-compose --profile with-postgres up -d
```

## Docker Commands

### Build

```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build ai-dev-system

# Build with no cache
docker-compose build --no-cache
```

### Run

```bash
# Start all services
docker-compose up -d

# Start specific service
docker-compose up -d ai-dev-system

# Start with profiles
docker-compose --profile with-git-server up -d

# View logs
docker-compose logs -f

# Follow logs for specific service
docker-compose logs -f ai-dev-system
```

### Manage

```bash
# List running containers
docker-compose ps

# Stop all services
docker-compose stop

# Stop specific service
docker-compose stop ai-dev-system

# Restart service
docker-compose restart ai-dev-system

# Remove containers
docker-compose down

# Remove containers and volumes
docker-compose down -v
```

### Execute Commands

```bash
# Access bash in container
docker-compose exec ai-dev-system bash

# Run a command directly
docker-compose exec ai-dev-system python -m src.main --task "Your task"

# Run tests
docker-compose exec ai-dev-system pytest tests/
```

## Development Workflow

### 1. Interactive Development

```bash
# Start in interactive mode
docker-compose up -d
docker-compose exec ai-dev-system bash

# Inside container
cd /app
python -m src.main --task "Create a Product entity"
```

### 2. Watch Mode (using volumes)

The `src/` directory is mounted as a volume, so changes to your local files are reflected immediately in the container.

### 3. Testing

```bash
# Run tests inside container
docker-compose exec ai-dev-system pytest tests/ -v

# Run specific test
docker-compose exec ai-dev-system pytest tests/test_agents.py -v
```

## Production Deployment

For production, use the production stage:

```bash
# Build production image
docker build -t ai-dev-system:prod -f docker/Dockerfile --target production .

# Run production container
docker run -d \
  --name ai-dev-prod \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/target_projects:/app/target_projects \
  -e OPENAI_API_KEY=your-key \
  ai-dev-system:prod
```

## Troubleshooting

### Container won't start

```bash
# Check logs
docker-compose logs ai-dev-system

# Check if ports are available
lsof -i :8080
lsof -i :9090
```

### Permission issues

```bash
# Fix ownership (on host)
sudo chown -R $USER:$USER target_projects/ logs/ workspace/
```

### Maven dependencies

Maven dependencies are cached in a volume for faster builds:

```bash
# Clear Maven cache if needed
docker-compose down -v
docker volume rm ai-springboot-dev-system_maven-cache
```

### Out of memory

```bash
# Increase Docker memory limit
# Docker Desktop: Settings > Resources > Memory

# Or run with increased memory
docker-compose run --rm -m 4g ai-dev-system
```

## Environment Variables

Key environment variables (set in `.env` or `docker-compose.yml`):

- `OPENAI_API_KEY`: OpenAI API key
- `ANTHROPIC_API_KEY`: Anthropic API key
- `DEFAULT_LLM_PROVIDER`: Choose `openai` or `anthropic`
- `TARGET_PROJECT_PATH`: Path to SpringBoot project
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `ENABLE_MEMORY`: Enable agent memory
- `ENABLE_DISCUSSION`: Enable AutoGen discussions

## Volumes

- `gitea-data`: Gitea data (Git repositories, users, etc.)
- `postgres-data`: PostgreSQL database files
- Maven cache: Maven dependencies cache

## Networks

All services are connected via the `ai-dev-network` bridge network, allowing inter-container communication.

## Security Notes

1. Never commit `.env` file with real API keys
2. Use secrets management for production deployments
3. The development container runs as root; production runs as non-root user `aidev`
4. Consider using Docker secrets or environment variables from CI/CD for sensitive data

## Performance Tips

1. Use bind mounts for development (already configured)
2. Use named volumes for data that doesn't need host access
3. Maven cache is persisted to speed up builds
4. Consider using `docker-compose build --parallel` for faster builds
