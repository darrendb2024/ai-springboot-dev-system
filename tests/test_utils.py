"""Tests for utility modules."""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime

from src.utils.logger import SystemLogger
from src.utils.human_approval import HumanApprovalManager


class TestSystemLogger:
    """Tests for SystemLogger."""
    
    def test_logger_initialization(self):
        """Test logger initialization."""
        logger = SystemLogger(name="test_logger", log_level="INFO")
        
        assert logger.name == "test_logger"
        assert logger.logger is not None
    
    def test_log_levels(self):
        """Test different log levels."""
        logger = SystemLogger(name="test_logger", log_level="DEBUG")
        
        # These should not raise exceptions
        logger.debug("Debug message")
        logger.info("Info message")
        logger.warning("Warning message")
        logger.error("Error message")
        logger.critical("Critical message")
    
    def test_agent_action_logging(self):
        """Test agent action logging."""
        logger = SystemLogger(name="test_logger", log_level="INFO")
        
        # Should not raise exception
        logger.agent_action("TestAgent", "test_action", "details")
    
    def test_tool_execution_logging(self):
        """Test tool execution logging."""
        logger = SystemLogger(name="test_logger", log_level="INFO")
        
        # Should not raise exception
        logger.tool_execution("TestTool", "success", 1.5)


class TestHumanApprovalManager:
    """Tests for HumanApprovalManager."""
    
    def test_approval_manager_initialization(self):
        """Test approval manager initialization."""
        manager = HumanApprovalManager()
        
        assert manager.approval_history == []
    
    @patch('builtins.input', return_value='yes')
    def test_request_approval_yes(self, mock_input):
        """Test requesting approval with 'yes' response."""
        manager = HumanApprovalManager()
        
        approved = manager.request_approval(
            approval_type="Test Approval",
            details="Test details"
        )
        
        assert approved is True
        assert len(manager.approval_history) == 1
        assert manager.approval_history[0]["approved"] is True
    
    @patch('builtins.input', return_value='no')
    def test_request_approval_no(self, mock_input):
        """Test requesting approval with 'no' response."""
        manager = HumanApprovalManager()
        
        approved = manager.request_approval(
            approval_type="Test Approval",
            details="Test details"
        )
        
        assert approved is False
        assert len(manager.approval_history) == 1
        assert manager.approval_history[0]["approved"] is False
    
    def test_get_approval_history(self):
        """Test getting approval history."""
        manager = HumanApprovalManager()
        
        # Manually add to history
        manager.approval_history.append({
            "timestamp": datetime.now().isoformat(),
            "type": "Test",
            "approved": True,
            "details": "Test details"
        })
        
        history = manager.get_approval_history()
        assert len(history) == 1
        assert history[0]["approved"] is True
    
    def test_clear_history(self):
        """Test clearing approval history."""
        manager = HumanApprovalManager()
        
        # Add some history
        manager.approval_history.append({"test": "data"})
        assert len(manager.approval_history) == 1
        
        # Clear
        manager.clear_history()
        assert len(manager.approval_history) == 0
