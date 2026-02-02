"""Bug Fixer Agent - Fixes bugs and optimizes code."""

from typing import List, Optional, Dict, Any
from crewai import Agent, Task

from ..utils.config import get_config
from ..utils.logger import get_logger
from ..utils.llm import create_llm
from ..tools.code_executor import CodeExecutor
from ..tools.file_operations import FileOperations
from ..tools.springboot_analyzer import SpringBootAnalyzer


class BugFixerAgent:
    """Agent responsible for fixing bugs and optimizing code."""
    
    def __init__(self, project_path: str):
        """Initialize Bug Fixer Agent.
        
        Args:
            project_path: Path to the target project
        """
        self.config = get_config()
        self.logger = get_logger()
        self.project_path = project_path
        
        # Initialize LLM
        self.llm = self._initialize_llm()
        
        # Initialize tools
        self.tools = self._initialize_tools()
        
        # Create agent
        self.agent = self._create_agent()
    
    def _initialize_llm(self):
        """Initialize the LLM for the agent."""
        return create_llm(self.config.get_llm_config())
    
    def _initialize_tools(self) -> List:
        """Initialize tools for the agent.
        
        Returns:
            List of tools
        """
        tools = []
        
        # Code Executor
        executor = CodeExecutor(
            project_path=self.project_path,
            sandbox_enabled=self.config.settings.sandbox_enabled,
            timeout=self.config.settings.execution_timeout
        )
        tools.append(executor)
        
        # File Operations
        file_ops = FileOperations(base_path=self.project_path)
        tools.append(file_ops)
        
        # SpringBoot Analyzer
        analyzer = SpringBootAnalyzer(project_path=self.project_path)
        tools.append(analyzer)
        
        return tools
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI agent.
        
        Returns:
            CrewAI Agent instance
        """
        agent_config = self.config.get_agent_definition("bug_fixer")
        
        agent = Agent(
            role=agent_config["role"],
            goal=agent_config["goal"],
            backstory=agent_config["backstory"],
            verbose=agent_config.get("verbose", True),
            allow_delegation=agent_config.get("allow_delegation", False),
            tools=self.tools,
            llm=self.llm,
            max_iter=agent_config.get("max_iterations", 8)
        )
        
        self.logger.info(f"Bug Fixer Agent created for project: {self.project_path}")
        
        return agent
    
    def create_task(
        self,
        issues: str,
        original_code: str,
        context: Optional[List[Task]] = None
    ) -> Task:
        """Create a bug fixing task for the agent.
        
        Args:
            issues: Issues to fix
            original_code: Original code that needs fixing
            context: Optional context from previous tasks
            
        Returns:
            CrewAI Task instance
        """
        task_config = self.config.get_task_definition("fix_bugs")
        
        description = task_config["description"].format(
            issues=issues,
            project_path=self.project_path,
            original_code=original_code
        )
        
        task = Task(
            description=description,
            expected_output=task_config["expected_output"],
            agent=self.agent,
            context=context
        )
        
        return task
    
    def fix_issues(
        self,
        issues: str,
        original_code: str,
        review_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Fix identified issues in code.
        
        Args:
            issues: Issues found in code review
            original_code: Original code that needs fixing
            review_context: Context from code review
            
        Returns:
            Fix results
        """
        self.logger.agent_action("BugFixer", "Fixing issues", issues[:100])
        
        # Create and execute task
        task = self.create_task(issues, original_code)
        
        try:
            out = task.execute_sync(agent=self.agent)
            result = out.raw if hasattr(out, "raw") else str(out)
            
            self.logger.agent_action("BugFixer", "Fixes applied")
            
            return {
                "success": True,
                "fixes": result,
                "agent": "bug_fixer"
            }
        except Exception as e:
            self.logger.error(f"Bug fixing failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "agent": "bug_fixer"
            }
    
    def get_agent(self) -> Agent:
        """Get the CrewAI agent instance.
        
        Returns:
            Agent instance
        """
        return self.agent
