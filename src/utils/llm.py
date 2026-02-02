"""LLM factory for agents and discussion groups."""

from typing import Any

from .config import LLMConfig


def create_llm(llm_config: LLMConfig, temperature_override: float | None = None) -> Any:
    """Create LangChain LLM from config.
    
    Args:
        llm_config: LLM configuration
        temperature_override: Optional temperature override
        
    Returns:
        LangChain Chat model (ChatOpenAI, ChatAnthropic, etc.)
    """
    from langchain_openai import ChatOpenAI
    from langchain_anthropic import ChatAnthropic

    temp = temperature_override if temperature_override is not None else llm_config.temperature

    if llm_config.provider == "openai":
        return ChatOpenAI(
            model=llm_config.model_name,
            api_key=llm_config.api_key,
            temperature=temp,
        )
    if llm_config.provider == "anthropic":
        return ChatAnthropic(
            model=llm_config.model_name,
            api_key=llm_config.api_key,
            temperature=temp,
        )
    if llm_config.provider == "deepseek":
        return ChatOpenAI(
            model=llm_config.model_name,
            api_key=llm_config.api_key,
            base_url="https://api.deepseek.com",
            temperature=temp,
        )
    raise ValueError(f"Unsupported LLM provider: {llm_config.provider}")


