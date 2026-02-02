"""Tests for configuration management."""

import pytest
from pathlib import Path
import tempfile
import yaml

from src.utils.config import ConfigManager, LLMConfig, ProjectConfig


class TestConfigManager:
    """Tests for ConfigManager."""
    
    @pytest.fixture
    def config_dir(self, temp_dir):
        """Create a temporary config directory with test configs."""
        # Create agents config
        agents_config = {
            "test_agent": {
                "role": "Test Agent",
                "goal": "Test goal",
                "backstory": "Test backstory",
                "verbose": True
            }
        }
        
        agents_file = temp_dir / "agents_config.yaml"
        with open(agents_file, 'w') as f:
            yaml.dump(agents_config, f)
        
        # Create tasks config
        tasks_config = {
            "test_task": {
                "description": "Test task description",
                "expected_output": "Test output",
                "agent": "test_agent"
            }
        }
        
        tasks_file = temp_dir / "tasks_config.yaml"
        with open(tasks_file, 'w') as f:
            yaml.dump(tasks_config, f)
        
        # Create .env file
        env_file = temp_dir / ".env"
        env_content = """
OPENAI_API_KEY=test-key
DEFAULT_LLM_PROVIDER=openai
TARGET_PROJECT_PATH=./test_project
"""
        env_file.write_text(env_content)
        
        return temp_dir
    
    def test_load_agents_config(self, config_dir):
        """Test loading agents configuration."""
        config = ConfigManager(config_dir)
        
        assert "test_agent" in config.agents_config
        assert config.agents_config["test_agent"]["role"] == "Test Agent"
    
    def test_load_tasks_config(self, config_dir):
        """Test loading tasks configuration."""
        config = ConfigManager(config_dir)
        
        assert "test_task" in config.tasks_config
        assert config.tasks_config["test_task"]["agent"] == "test_agent"
    
    def test_get_agent_definition(self, config_dir):
        """Test getting agent definition."""
        config = ConfigManager(config_dir)
        agent_def = config.get_agent_definition("test_agent")
        
        assert agent_def["role"] == "Test Agent"
        assert agent_def["goal"] == "Test goal"
    
    def test_get_task_definition(self, config_dir):
        """Test getting task definition."""
        config = ConfigManager(config_dir)
        task_def = config.get_task_definition("test_task")
        
        assert task_def["description"] == "Test task description"
        assert task_def["agent"] == "test_agent"
    
    def test_get_llm_config(self, config_dir):
        """Test getting LLM configuration."""
        config = ConfigManager(config_dir)
        llm_config = config.get_llm_config()
        
        assert isinstance(llm_config, LLMConfig)
        assert llm_config.provider == "openai"
        assert llm_config.api_key == "test-key"
    
    def test_get_project_config(self, config_dir):
        """Test getting project configuration."""
        config = ConfigManager(config_dir)
        project_config = config.get_project_config()
        
        assert isinstance(project_config, ProjectConfig)
        assert str(project_config.path) == "./test_project"


class TestLLMConfig:
    """Tests for LLMConfig model."""
    
    def test_create_llm_config(self):
        """Test creating LLM configuration."""
        config = LLMConfig(
            provider="openai",
            api_key="test-key",
            model_name="gpt-4"
        )
        
        assert config.provider == "openai"
        assert config.api_key == "test-key"
        assert config.model_name == "gpt-4"
        assert config.temperature == 0.7  # default
    
    def test_llm_config_validation(self):
        """Test LLM config validation."""
        with pytest.raises(Exception):
            # Missing required fields
            LLMConfig(provider="openai")
