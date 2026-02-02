"""Logging configuration and filters."""

import logging
from typing import Optional


class CrewAIEventsBusFilter(logging.Filter):
    """Filter to suppress known CrewAI EventsBus warnings."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Filter out specific CrewAI warnings.
        
        Args:
            record: Log record to filter
            
        Returns:
            True to allow the log, False to suppress it
        """
        # Suppress "empty scope stack" warnings - these are harmless
        if record.name == "CrewAIEventsBus":
            if "empty scope stack" in record.getMessage():
                return False  # Suppress this warning
        
        return True  # Allow all other logs


def configure_logging(log_level: str = "INFO", suppress_crewai_warnings: bool = True) -> None:
    """Configure logging with optional CrewAI warning suppression.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        suppress_crewai_warnings: Whether to suppress known harmless CrewAI warnings
    """
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    
    # Apply filter to suppress CrewAI warnings if requested
    if suppress_crewai_warnings:
        crewai_logger = logging.getLogger("CrewAIEventsBus")
        crewai_logger.addFilter(CrewAIEventsBusFilter())
        
        # Also apply to any existing handlers
        for handler in root_logger.handlers:
            handler.addFilter(CrewAIEventsBusFilter())


def get_crewai_event_logger() -> Optional[logging.Logger]:
    """Get the CrewAI events logger if available.
    
    Returns:
        Logger instance or None if not found
    """
    try:
        return logging.getLogger("CrewAIEventsBus")
    except Exception:
        return None


# Usage in main.py or app initialization:
# from src.utils.logging_config import configure_logging
# configure_logging(log_level="INFO", suppress_crewai_warnings=True)
