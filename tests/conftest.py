"""Pytest configuration and fixtures."""

import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, MagicMock

from src.utils.config import ConfigManager, Settings
from src.utils.logger import SystemLogger


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    temp = tempfile.mkdtemp()
    yield Path(temp)
    shutil.rmtree(temp)


@pytest.fixture
def mock_config():
    """Create a mock configuration."""
    config = Mock(spec=ConfigManager)
    config.settings = Mock(spec=Settings)
    
    # LLM config
    config.settings.openai_api_key = "test-key"
    config.settings.openai_model_name = "gpt-4"
    config.settings.default_llm_provider = "openai"
    
    # Project config
    config.settings.target_project_path = "./test_project"
    config.settings.workspace_path = "./test_workspace"
    config.settings.git_user_name = "Test User"
    config.settings.git_user_email = "test@example.com"
    
    # Agent config
    config.settings.max_iterations = 5
    config.settings.agent_timeout = 60
    config.settings.enable_memory = True
    config.settings.enable_discussion = False  # Disable for faster tests
    
    # Human loop config
    config.settings.require_human_approval_analysis = False
    config.settings.require_human_approval_code_review = False
    config.settings.require_human_approval_commit = False
    
    # Execution config
    config.settings.sandbox_enabled = True
    config.settings.execution_timeout = 30
    
    # Logging
    config.settings.log_level = "INFO"
    config.settings.log_file = "./test.log"
    config.settings.enable_rich_console = False
    
    return config


@pytest.fixture
def mock_logger():
    """Create a mock logger."""
    logger = Mock(spec=SystemLogger)
    return logger


@pytest.fixture
def sample_java_code():
    """Sample Java code for testing."""
    return """
package com.example.demo;

import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/users")
public class UserController {
    
    @GetMapping
    public List<User> getAllUsers() {
        return userService.findAll();
    }
    
    @PostMapping
    public User createUser(@RequestBody User user) {
        return userService.save(user);
    }
}
"""


@pytest.fixture
def sample_pom_xml():
    """Sample pom.xml for testing."""
    return """<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0">
    <modelVersion>4.0.0</modelVersion>
    
    <groupId>com.example</groupId>
    <artifactId>test</artifactId>
    <version>1.0.0</version>
    
    <properties>
        <java.version>17</java.version>
    </properties>
    
    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
    </dependencies>
</project>
"""


@pytest.fixture
def mock_llm():
    """Create a mock LLM."""
    llm = MagicMock()
    llm.invoke = Mock(return_value="Mocked LLM response")
    return llm
