"""Logging utilities for the AI Development System."""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

try:
    from rich.console import Console
    from rich.logging import RichHandler
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

try:
    import colorlog
    COLORLOG_AVAILABLE = True
except ImportError:
    COLORLOG_AVAILABLE = False


class SystemLogger:
    """Custom logger for the AI Development System."""
    
    def __init__(
        self,
        name: str = "ai-dev-system",
        log_level: str = "INFO",
        log_file: Optional[str] = None,
        enable_rich: bool = True
    ):
        """Initialize the logger.
        
        Args:
            name: Logger name
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Path to log file (optional)
            enable_rich: Enable rich console output
        """
        self.name = name
        self.log_level = getattr(logging, log_level.upper())
        self.log_file = log_file
        self.enable_rich = enable_rich and RICH_AVAILABLE
        
        self.logger = self._setup_logger()
    
    def _setup_logger(self) -> logging.Logger:
        """Setup and configure the logger.
        
        Returns:
            Configured logger instance
        """
        logger = logging.getLogger(self.name)
        logger.setLevel(self.log_level)
        logger.handlers.clear()
        
        # Console handler
        if self.enable_rich:
            console_handler = RichHandler(
                rich_tracebacks=True,
                markup=True,
                show_time=True,
                show_path=False
            )
        else:
            console_handler = logging.StreamHandler(sys.stdout)
            if COLORLOG_AVAILABLE:
                console_formatter = colorlog.ColoredFormatter(
                    "%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                    datefmt="%Y-%m-%d %H:%M:%S",
                    log_colors={
                        'DEBUG': 'cyan',
                        'INFO': 'green',
                        'WARNING': 'yellow',
                        'ERROR': 'red',
                        'CRITICAL': 'red,bg_white',
                    }
                )
            else:
                console_formatter = logging.Formatter(
                    "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                    datefmt="%Y-%m-%d %H:%M:%S"
                )
            console_handler.setFormatter(console_formatter)
        
        console_handler.setLevel(self.log_level)
        logger.addHandler(console_handler)
        
        # File handler
        if self.log_file:
            log_path = Path(self.log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_path, encoding='utf-8')
            file_formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            )
            file_handler.setFormatter(file_formatter)
            file_handler.setLevel(self.log_level)
            logger.addHandler(file_handler)
        
        return logger
    
    def debug(self, message: str):
        """Log debug message."""
        self.logger.debug(message)
    
    def info(self, message: str):
        """Log info message."""
        self.logger.info(message)
    
    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message."""
        self.logger.error(message)
    
    def critical(self, message: str):
        """Log critical message."""
        self.logger.critical(message)
    
    def agent_action(self, agent_name: str, action: str, details: str = ""):
        """Log agent action.
        
        Args:
            agent_name: Name of the agent
            action: Action being performed
            details: Additional details
        """
        message = f"[Agent: {agent_name}] {action}"
        if details:
            message += f" - {details}"
        self.info(message)
    
    def tool_execution(self, tool_name: str, status: str, execution_time: float = 0):
        """Log tool execution.
        
        Args:
            tool_name: Name of the tool
            status: Execution status (success, failed, etc.)
            execution_time: Execution time in seconds
        """
        message = f"[Tool: {tool_name}] Status: {status}"
        if execution_time > 0:
            message += f" (took {execution_time:.2f}s)"
        self.info(message)
    
    def human_approval_request(self, approval_type: str, details: str = ""):
        """Log human approval request.
        
        Args:
            approval_type: Type of approval needed
            details: Additional details
        """
        message = f"[Human Approval Required] {approval_type}"
        if details:
            message += f" - {details}"
        self.warning(message)
    
    def human_approval_response(self, approved: bool, notes: str = ""):
        """Log human approval response.
        
        Args:
            approved: Whether the request was approved
            notes: Additional notes from human
        """
        status = "APPROVED" if approved else "REJECTED"
        message = f"[Human Response] {status}"
        if notes:
            message += f" - {notes}"
        self.info(message)


# Global logger instance
_logger: Optional[SystemLogger] = None


def get_logger() -> SystemLogger:
    """Get the global logger instance.
    
    Returns:
        SystemLogger instance
    """
    global _logger
    if _logger is None:
        from .config import get_config
        config = get_config()
        _logger = SystemLogger(
            log_level=config.settings.log_level,
            log_file=config.settings.log_file,
            enable_rich=config.settings.enable_rich_console
        )
    return _logger


def initialize_logger(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    enable_rich: bool = True
) -> SystemLogger:
    """Initialize the global logger.
    
    Args:
        log_level: Logging level
        log_file: Path to log file
        enable_rich: Enable rich console output
        
    Returns:
        SystemLogger instance
    """
    global _logger
    _logger = SystemLogger(
        log_level=log_level,
        log_file=log_file,
        enable_rich=enable_rich
    )
    return _logger
