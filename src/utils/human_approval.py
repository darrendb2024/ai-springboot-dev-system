"""Human approval manager for human-in-the-loop workflow."""

import sys
from typing import Optional
from datetime import datetime

from .logger import get_logger


class HumanApprovalManager:
    """Manages human approval requests in the workflow."""
    
    def __init__(self):
        """Initialize the approval manager."""
        self.logger = get_logger()
        self.approval_history = []
    
    def request_approval(
        self,
        approval_type: str,
        details: str,
        timeout: int = 600
    ) -> bool:
        """Request human approval.
        
        Args:
            approval_type: Type of approval being requested
            details: Details of what needs approval
            timeout: Timeout in seconds (currently not enforced in CLI)
            
        Returns:
            True if approved, False if rejected
        """
        self.logger.human_approval_request(approval_type, details[:200])
        
        print("\n" + "=" * 80)
        print(f"HUMAN APPROVAL REQUIRED: {approval_type}")
        print("=" * 80)
        print(f"\nDetails:\n{details}")
        print("\n" + "=" * 80)
        
        approved = self._get_user_decision()
        
        approval_record = {
            "timestamp": datetime.now().isoformat(),
            "type": approval_type,
            "approved": approved,
            "details": details[:500]  # Truncate for history
        }
        self.approval_history.append(approval_record)
        
        self.logger.human_approval_response(approved)
        
        return approved
    
    def _get_user_decision(self) -> bool:
        """Get approval decision from user via CLI.
        
        Returns:
            True if approved, False if rejected
        """
        while True:
            try:
                response = input("\nDo you approve? (yes/no/y/n): ").strip().lower()
                
                if response in ["yes", "y"]:
                    return True
                elif response in ["no", "n"]:
                    return False
                else:
                    print("Invalid response. Please enter 'yes' or 'no'.")
                    
            except (EOFError, KeyboardInterrupt):
                print("\nApproval interrupted. Treating as rejection.")
                return False
    
    def get_approval_history(self) -> list:
        """Get history of all approval requests.
        
        Returns:
            List of approval records
        """
        return self.approval_history.copy()
    
    def clear_history(self):
        """Clear approval history."""
        self.approval_history = []
        self.logger.info("Approval history cleared")


class WebApprovalManager(HumanApprovalManager):
    """Web-based approval manager (for future implementation).
    
    This would integrate with a web UI for approvals.
    """
    
    def __init__(self, web_ui_url: Optional[str] = None):
        """Initialize web approval manager.
        
        Args:
            web_ui_url: URL of the web UI for approvals
        """
        super().__init__()
        self.web_ui_url = web_ui_url or "http://localhost:8080"
        self.pending_approvals = {}
    
    def request_approval(
        self,
        approval_type: str,
        details: str,
        timeout: int = 600
    ) -> bool:
        """Request approval via web UI.
        
        This is a placeholder for future web UI integration.
        For now, falls back to CLI approval.
        
        Args:
            approval_type: Type of approval
            details: Details to display
            timeout: Timeout in seconds
            
        Returns:
            True if approved
        """
        self.logger.warning(
            "Web approval not yet implemented. Falling back to CLI approval."
        )
        return super().request_approval(approval_type, details, timeout)
    
    def _create_approval_request(
        self,
        approval_type: str,
        details: str
    ) -> str:
        """Create an approval request in the web UI.
        
        Args:
            approval_type: Type of approval
            details: Details
            
        Returns:
            Approval request ID
        """
        # Future implementation: POST to web UI API
        # For now, return a mock ID
        request_id = f"approval_{datetime.now().timestamp()}"
        self.pending_approvals[request_id] = {
            "type": approval_type,
            "details": details,
            "status": "pending"
        }
        return request_id
    
    def _wait_for_approval(
        self,
        request_id: str,
        timeout: int
    ) -> bool:
        """Wait for approval response from web UI.
        
        Args:
            request_id: Approval request ID
            timeout: Timeout in seconds
            
        Returns:
            True if approved
        """
        # Future implementation: Poll web UI API for approval status
        # For now, return False
        return False
