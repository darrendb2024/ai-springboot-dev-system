# Contributing to AI SpringBoot Development System

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Help others learn and grow

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in Issues
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (OS, Python version, etc.)
   - Relevant logs or screenshots

### Suggesting Features

1. Check if the feature has been suggested
2. Create an issue with:
   - Clear description of the feature
   - Use cases and benefits
   - Possible implementation approach
   - Any potential drawbacks

### Contributing Code

#### Setup Development Environment

```bash
# Clone your fork
git clone https://github.com/your-username/ai-springboot-dev-system.git
cd ai-springboot-dev-system

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies including dev tools
pip install -r requirements.txt
pip install pytest black flake8 mypy

# Run tests to ensure everything works
pytest
```

#### Making Changes

1. Create a new branch:
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/issue-number-description
```

2. Make your changes following our coding standards

3. Write or update tests

4. Run tests and linters:
```bash
# Run tests
pytest

# Format code
black src/ tests/

# Check code style
flake8 src/ tests/

# Type checking
mypy src/
```

5. Commit your changes:
```bash
git add .
git commit -m "feat: add new feature description"
```

Use conventional commits:
- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation changes
- `test:` test additions or changes
- `refactor:` code refactoring
- `chore:` maintenance tasks

6. Push and create PR:
```bash
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub.

## Coding Standards

### Python Code Style

- Follow PEP 8
- Use Black for formatting
- Maximum line length: 100 characters
- Use type hints where appropriate
- Write docstrings for public functions/classes

Example:
```python
def process_task(
    task_description: str,
    project_path: Path,
    config: Optional[Config] = None
) -> Dict[str, Any]:
    """Process a development task.
    
    Args:
        task_description: Description of the task to process
        project_path: Path to the SpringBoot project
        config: Optional configuration override
        
    Returns:
        Dictionary containing task results
        
    Raises:
        ValueError: If task_description is empty
    """
    pass
```

### Project Structure

```
src/
├── agents/          # Agent implementations
├── tools/           # Custom tools
├── workflows/       # Workflow orchestration
├── utils/           # Utility functions
└── autogen_groups/  # AutoGen discussion groups
```

### Testing

- Write tests for new features
- Maintain or improve code coverage
- Use pytest fixtures for common setups
- Mock external dependencies (LLM APIs, Git, etc.)

Example:
```python
def test_analyzer_with_mock(mock_config):
    """Test analyzer with mocked configuration."""
    analyzer = SpringBootAnalyzer(
        project_path="/test/path",
        config=mock_config
    )
    
    result = analyzer.analyze()
    
    assert result["success"] is True
    assert "structure" in result
```

### Documentation

- Update README.md for user-facing changes
- Add docstrings to new functions/classes
- Update relevant docs in `docs/` directory
- Include examples in docstrings

## Areas for Contribution

### High Priority

- [ ] Web UI for easier interaction
- [ ] Support for Gradle projects
- [ ] Enhanced error handling and recovery
- [ ] Performance optimizations
- [ ] Integration tests with real SpringBoot projects

### Good First Issues

- [ ] Improve logging messages
- [ ] Add more unit tests
- [ ] Fix documentation typos
- [ ] Add new tool implementations
- [ ] Improve error messages

### Advanced Features

- [ ] Support for microservices architecture
- [ ] Kubernetes deployment support
- [ ] CI/CD pipeline integration
- [ ] Multi-project workspace support
- [ ] Custom agent creation framework

## Pull Request Process

1. Ensure all tests pass
2. Update documentation
3. Add tests for new functionality
4. Follow commit message conventions
5. Link related issues in PR description
6. Request review from maintainers

### PR Review Criteria

- Code quality and readability
- Test coverage
- Documentation completeness
- Performance impact
- Breaking changes justification
- Alignment with project goals

## Development Workflow

### Working on an Issue

1. Comment on the issue to claim it
2. Create a branch
3. Make changes
4. Create PR with reference to issue
5. Address review feedback
6. Merge after approval

### Adding New Agents

1. Create agent file in `src/agents/`
2. Add agent configuration in `config/agents_config.yaml`
3. Create corresponding tasks in `config/tasks_config.yaml`
4. Write tests in `tests/test_agents.py`
5. Document in `docs/ARCHITECTURE.md`

### Adding New Tools

1. Create tool file in `src/tools/`
2. Inherit from `BaseDevTool`
3. Implement `_run()` method
4. Write tests in `tests/test_tools.py`
5. Update tool documentation

## Testing Guidelines

### Unit Tests

Test individual components in isolation:

```python
def test_file_operations_read(temp_dir):
    """Test reading a file."""
    file_ops = FileOperations(base_path=str(temp_dir))
    
    # Setup
    test_file = temp_dir / "test.txt"
    test_file.write_text("content")
    
    # Execute
    result = file_ops._run("read", file_path="test.txt")
    
    # Assert
    assert result["success"]
    assert result["content"] == "content"
```

### Integration Tests

Test component interactions:

```python
@pytest.mark.integration
def test_full_workflow(sample_project):
    """Test complete development workflow."""
    crew = DevelopmentCrew(sample_project)
    
    result = crew.execute_full_workflow(
        task_description="Add health endpoint"
    )
    
    assert result["success"]
    assert all(stage in result["stages"] for stage in 
               ["analysis", "development", "review"])
```

## Release Process

1. Update version in `src/__init__.py`
2. Update CHANGELOG.md
3. Create release tag
4. Build Docker images
5. Publish release notes

## Questions?

- Check existing issues and discussions
- Ask in GitHub Discussions
- Contact maintainers

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to make AI-assisted development better!
