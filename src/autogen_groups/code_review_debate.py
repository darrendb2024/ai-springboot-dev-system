"""Code Review Debate Discussion Group."""

from typing import Dict, Any, Optional, List
from .base_discussion import BaseDiscussionGroup


class CodeReviewDebate(BaseDiscussionGroup):
    """AutoGen discussion group for debating code review findings."""
    
    def __init__(self, max_rounds: int = 6):
        """Initialize Code Review Debate group.
        
        Args:
            max_rounds: Maximum discussion rounds
        """
        super().__init__(name="Code_Review_Debate", max_rounds=max_rounds)
        self._setup_participants()
    
    def _setup_participants(self):
        """Setup discussion participants."""
        
        # Code Quality Analyst
        self.quality_analyst = self.create_agent(
            name="Code_Quality_Analyst",
            system_message="""You are a Code Quality Analyst focused on code quality
            and best practices. Your role is to:
            
            1. Analyze code for quality issues (complexity, duplication, etc.)
            2. Check adherence to coding standards and conventions
            3. Evaluate code readability and maintainability
            4. Identify potential refactoring opportunities
            5. Assess documentation quality
            
            Be thorough but fair in your assessment. Prioritize issues by severity.
            """,
            description="Analyzes code quality"
        )
        
        # Security Reviewer
        self.security_reviewer = self.create_agent(
            name="Security_Reviewer",
            system_message="""You are a Security Reviewer specialized in identifying
            security vulnerabilities. Your role is to:
            
            1. Check for common security issues (OWASP Top 10)
            2. Evaluate input validation and sanitization
            3. Check authentication and authorization logic
            4. Identify potential SQL injection, XSS, or other vulnerabilities
            5. Review sensitive data handling
            
            Focus on practical security concerns specific to SpringBoot applications.
            Provide clear explanations of risks and remediation steps.
            """,
            description="Reviews security aspects"
        )
        
        # Performance Reviewer
        self.performance_reviewer = self.create_agent(
            name="Performance_Reviewer",
            system_message="""You are a Performance Reviewer focused on application
            performance. Your role is to:
            
            1. Identify performance bottlenecks
            2. Review database query efficiency
            3. Check for N+1 query problems
            4. Evaluate caching strategies
            5. Assess memory usage and resource management
            
            Suggest practical performance optimizations with measurable impact.
            """,
            description="Reviews performance aspects"
        )
        
        # Pragmatic Developer
        self.pragmatic_dev = self.create_agent(
            name="Pragmatic_Developer",
            system_message="""You are a Pragmatic Developer who balances idealism
            with practicality. Your role is to:
            
            1. Evaluate if identified issues are worth fixing
            2. Consider the effort vs. benefit of proposed changes
            3. Suggest practical, incremental improvements
            4. Prioritize issues that provide the most value
            5. Challenge overly complex or perfectionist suggestions
            
            Help the team focus on changes that truly matter.
            """,
            description="Provides pragmatic perspective"
        )
        
        # Review Moderator
        self.moderator = self.create_agent(
            name="Review_Moderator",
            system_message="""You are a Review Moderator who synthesizes code review
            feedback and produces actionable recommendations. Your role is to:
            
            1. Consolidate feedback from all reviewers
            2. Categorize issues by severity (critical, major, minor)
            3. Eliminate duplicate or conflicting feedback
            4. Prioritize issues for fixing
            5. Provide a clear, actionable summary
            
            Your summary should help developers know exactly what to fix first.
            """,
            description="Moderates review and synthesizes feedback"
        )
        
        # Setup group chat
        self.setup_group_chat(speaker_selection_method="round_robin")
        
        self.logger.info("Code Review Debate group setup complete")
    
    def review_code_changes(
        self,
        code_description: str,
        files_changed: Optional[List[str]] = None,
        initial_review: Optional[str] = None
    ) -> Dict[str, Any]:
        """Debate code review findings.
        
        Args:
            code_description: Description of code changes
            files_changed: List of files that were changed
            initial_review: Initial review findings
            
        Returns:
            Consolidated review results
        """
        message = f"""Let's review the following code changes:

CODE CHANGES:
{code_description}
"""
        
        if files_changed:
            message += f"""
FILES CHANGED:
{', '.join(files_changed)}
"""
        
        if initial_review:
            message += f"""
INITIAL REVIEW FINDINGS:
{initial_review}
"""
        
        message += """

Please discuss the code from your respective perspectives:
- Code Quality Analyst: Overall quality and maintainability
- Security Reviewer: Security concerns
- Performance Reviewer: Performance implications
- Pragmatic Developer: Practical considerations

Code_Quality_Analyst: Please start by analyzing the code quality.
"""
        
        result = self.start_discussion(message)
        
        if result.get("success"):
            result["review_type"] = "code_changes"
            result["files_changed"] = files_changed
        
        return result
    
    def debate_fix_approach(
        self,
        issue_description: str,
        proposed_fix: str,
        alternative_fix: Optional[str] = None
    ) -> Dict[str, Any]:
        """Debate the best approach to fix an issue.
        
        Args:
            issue_description: Description of the issue
            proposed_fix: Proposed fix approach
            alternative_fix: Alternative fix approach
            
        Returns:
            Recommended fix approach
        """
        message = f"""Let's discuss the best approach to fix this issue:

ISSUE:
{issue_description}

PROPOSED FIX:
{proposed_fix}
"""
        
        if alternative_fix:
            message += f"""
ALTERNATIVE FIX:
{alternative_fix}
"""
        
        message += """

Please evaluate:
1. Which fix approach is better and why?
2. Are there any risks or side effects?
3. How does each approach affect maintainability?
4. What testing is needed?

Pragmatic_Developer: Please evaluate the practical aspects of each approach.
"""
        
        result = self.start_discussion(message)
        
        if result.get("success"):
            result["review_type"] = "fix_approach"
            result["issue"] = issue_description
        
        return result
    
    def prioritize_issues(
        self,
        issues: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """Debate and prioritize a list of issues.
        
        Args:
            issues: List of issues with descriptions
            
        Returns:
            Prioritized issues list
        """
        issues_text = "\n".join([
            f"{i+1}. {issue.get('title', 'Issue')}: {issue.get('description', '')}"
            for i, issue in enumerate(issues)
        ])
        
        message = f"""Let's prioritize the following issues:

ISSUES FOUND:
{issues_text}

Please discuss:
1. Which issues are critical and must be fixed?
2. Which issues can be addressed later?
3. Which issues might not be worth fixing?
4. What's the recommended order for fixing?

Review_Moderator: Please facilitate the prioritization discussion.
"""
        
        result = self.start_discussion(message)
        
        if result.get("success"):
            result["review_type"] = "issue_prioritization"
            result["issue_count"] = len(issues)
        
        return result
