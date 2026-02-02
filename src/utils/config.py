"""Configuration management for the AI Development System."""

import os
from pathlib import Path
from typing import Dict, Any, Optional
import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class LLMConfig(BaseModel):
    """LLM Provider Configuration."""
    provider: str = Field(
        default="openai",
        description="LLM provider (openai, anthropic, or deepseek)"
    )
    api_key: str = Field(description="API key for the LLM provider")
    model_name: str = Field(description="Model name to use")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=4000, gt=0)


class ProjectConfig(BaseModel):
    """Target project configuration."""
    path: Path = Field(description="Path to the target SpringBoot project")
    workspace_path: Path = Field(description="Workspace directory for temporary files")
    git_user_name: str = Field(default="AI Development System")
    git_user_email: str = Field(default="ai-dev@example.com")
    git_default_branch: str = Field(default="main")


class AgentConfig(BaseModel):
    """Agent execution configuration."""
    max_iterations: int = Field(default=10, gt=0)
    agent_timeout: int = Field(default=300, gt=0)
    enable_memory: bool = Field(default=True)
    enable_discussion: bool = Field(default=True)
    max_parallel_agents: int = Field(default=3, gt=0)


class HumanLoopConfig(BaseModel):
    """Human-in-the-loop configuration."""
    require_approval_analysis: bool = Field(default=True)
    require_approval_code_review: bool = Field(default=True)
    require_approval_commit: bool = Field(default=True)
    approval_timeout: int = Field(default=600, gt=0)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # LLM Configuration
    openai_api_key: Optional[str] = None
    openai_model_name: str = "gpt-4-turbo-preview"
    openai_api_base: Optional[str] = None
    openai_base_url: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    anthropic_model_name: str = "claude-3-opus-20240229"
    deepseek_api_key: Optional[str] = None
    deepseek_model_name: str = "deepseek-chat"
    default_llm_provider: str = "openai"

    # CrewAI Platform (optional: tracing, deploy to AMP)
    crewai_api_key: Optional[str] = None
    
    # Project Configuration
    target_project_path: str = "./target_projects/sample-webapp"
    workspace_path: str = "./workspace"
    git_user_name: str = "AI Development System"
    git_user_email: str = "ai-dev@example.com"
    git_default_branch: str = "main"
    
    # Agent Configuration
    max_iterations: int = 10
    agent_timeout: int = 300
    enable_memory: bool = True
    enable_discussion: bool = True
    max_parallel_agents: int = 3
    
    # Human-in-the-Loop
    require_human_approval_analysis: bool = True
    require_human_approval_code_review: bool = True
    require_human_approval_commit: bool = True
    approval_timeout: int = 600
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "./logs/ai-dev-system.log"
    enable_rich_console: bool = True
    
    # Code Execution
    sandbox_enabled: bool = True
    execution_timeout: int = 60
    maven_home: Optional[str] = None
    java_home: Optional[str] = None
    
    # Performance
    cache_enabled: bool = True
    cache_ttl: int = 3600
    enable_adaptive_iterations: bool = True
    export_project_state_md: bool = True
    
    # Observability
    enable_tracing: bool = True
    enable_metrics: bool = True
    metrics_port: int = 9090
    langfuse_secret_key: Optional[str] = None
    langfuse_public_key: Optional[str] = None
    langfuse_base_url: str = "https://cloud.langfuse.com"
    
    class Config:
        env_file = "config/.env"
        env_file_encoding = "utf-8"


class ConfigManager:
    """Manages application configuration."""
    
    def __init__(self, config_dir: Optional[Path] = None):
        """Initialize configuration manager.
        
        Args:
            config_dir: Directory containing configuration files
        """
        if config_dir is None:
            config_dir = Path(__file__).parent.parent.parent / "config"
        
        self.config_dir = Path(config_dir)
        self.settings = self._load_settings()
        self.agents_config = self._load_yaml_config("agents_config.yaml")
        self.tasks_config = self._load_yaml_config("tasks_config.yaml")
    
    def _load_settings(self) -> Settings:
        """Load settings from environment variables."""
        # Load .env file from config directory (override=True so config/.env wins over shell env)
        env_file = self.config_dir / ".env"
        if env_file.exists():
            load_dotenv(env_file, override=True)
        
        return Settings()
    
    def _load_yaml_config(self, filename: str) -> Dict[str, Any]:
        """Load YAML configuration file.
        
        Args:
            filename: Name of the YAML file to load
            
        Returns:
            Dictionary containing the configuration
        """
        config_path = self.config_dir / filename
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def get_llm_config(self) -> LLMConfig:
        """Get LLM configuration based on the default provider.
        
        Returns:
            LLM configuration
        """
        provider = self.settings.default_llm_provider.lower()
        
        if provider == "openai":
            if not self.settings.openai_api_key:
                raise ValueError("OpenAI API key not set in environment")
            return LLMConfig(
                provider="openai",
                api_key=self.settings.openai_api_key,
                model_name=self.settings.openai_model_name
            )
        elif provider == "anthropic":
            if not self.settings.anthropic_api_key:
                raise ValueError("Anthropic API key not set in environment")
            return LLMConfig(
                provider="anthropic",
                api_key=self.settings.anthropic_api_key,
                model_name=self.settings.anthropic_model_name
            )
        elif provider == "deepseek":
            if not self.settings.deepseek_api_key:
                raise ValueError("DeepSeek API key not set in environment")
            return LLMConfig(
                provider="deepseek",
                api_key=self.settings.deepseek_api_key,
                model_name=self.settings.deepseek_model_name
            )
        else:
            raise ValueError(
                f"Unsupported LLM provider: {provider}. "
                "Use openai, anthropic, or deepseek."
            )
    
    def get_project_config(self) -> ProjectConfig:
        """Get project configuration.
        
        Returns:
            Project configuration
        """
        return ProjectConfig(
            path=Path(self.settings.target_project_path),
            workspace_path=Path(self.settings.workspace_path),
            git_user_name=self.settings.git_user_name,
            git_user_email=self.settings.git_user_email,
            git_default_branch=self.settings.git_default_branch
        )
    
    def get_agent_config(self) -> AgentConfig:
        """Get agent configuration.
        
        Returns:
            Agent configuration
        """
        return AgentConfig(
            max_iterations=self.settings.max_iterations,
            agent_timeout=self.settings.agent_timeout,
            enable_memory=self.settings.enable_memory,
            enable_discussion=self.settings.enable_discussion,
            max_parallel_agents=self.settings.max_parallel_agents
        )
    
    def get_human_loop_config(self) -> HumanLoopConfig:
        """Get human-in-the-loop configuration.
        
        Returns:
            Human-in-the-loop configuration
        """
        return HumanLoopConfig(
            require_approval_analysis=self.settings.require_human_approval_analysis,
            require_approval_code_review=self.settings.require_human_approval_code_review,
            require_approval_commit=self.settings.require_human_approval_commit,
            approval_timeout=self.settings.approval_timeout
        )
    
    def get_agent_definition(self, agent_name: str) -> Dict[str, Any]:
        """Get agent definition from configuration.
        
        Args:
            agent_name: Name of the agent
            
        Returns:
            Agent definition dictionary
        """
        if agent_name not in self.agents_config:
            raise ValueError(f"Agent '{agent_name}' not found in configuration")
        
        return self.agents_config[agent_name]
    
    def get_task_definition(self, task_name: str) -> Dict[str, Any]:
        """Get task definition from configuration.
        
        Args:
            task_name: Name of the task
            
        Returns:
            Task definition dictionary
        """
        if task_name not in self.tasks_config:
            raise ValueError(f"Task '{task_name}' not found in configuration")
        
        return self.tasks_config[task_name]


# Global configuration instance
_config_manager: Optional[ConfigManager] = None


def get_config() -> ConfigManager:
    """Get the global configuration manager instance.
    
    Returns:
        ConfigManager instance
    """
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def initialize_config(config_dir: Optional[Path] = None) -> ConfigManager:
    """Initialize the global configuration manager.
    
    Args:
        config_dir: Directory containing configuration files
        
    Returns:
        ConfigManager instance
    """
    global _config_manager
    _config_manager = ConfigManager(config_dir)
    return _config_manager
