"""Base tool class for creating custom CrewAI tools."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class BaseDevTool(BaseTool, ABC):
    """Base class for development tools."""
    
    name: str = Field(..., description="Tool name")
    description: str = Field(..., description="Tool description")
    
    def __init__(self, **data):
        """Initialize the tool."""
        super().__init__(**data)
    
    @abstractmethod
    def _run(self, *args: Any, **kwargs: Any) -> Any:
        """Execute the tool's main functionality.
        
        This method must be implemented by subclasses.
        """
        pass
    
    def _handle_error(self, error: Exception) -> Dict[str, Any]:
        """Handle tool execution errors.
        
        Args:
            error: The exception that occurred
            
        Returns:
            Error information dictionary
        """
        from ..utils.logger import get_logger
        logger = get_logger()
        
        error_msg = f"Tool '{self.name}' failed: {str(error)}"
        logger.error(error_msg)
        
        return {
            "success": False,
            "error": str(error),
            "error_type": type(error).__name__
        }
    
    def execute_safe(self, *args: Any, **kwargs: Any) -> Dict[str, Any]:
        """Safely execute the tool with error handling.
        
        Returns:
            Execution result dictionary
        """
        try:
            result = self._run(*args, **kwargs)
            return {
                "success": True,
                "result": result
            }
        except Exception as e:
            return self._handle_error(e)
