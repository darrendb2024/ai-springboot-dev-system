"""Code Reviewer Agent - Reviews code quality and best practices."""

from typing import List, Optional, Dict, Any
from crewai import Agent, Task

from ..utils.config import get_config
from ..utils.logger import get_logger
from ..utils.llm import create_llm
from ..tools.file_operations import FileOperations
from ..tools.springboot_analyzer import SpringBootAnalyzer
from ..tools.code_executor import CodeExecutor


class CodeReviewerAgent:
    """Agent responsible for reviewing code quality."""
    
    def __init__(self, project_path: str):
        """Initialize Code Reviewer Agent.
        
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
        return create_llm(
            self.config.get_llm_config(),
            temperature_override=0.3,
        )
    
    def _initialize_tools(self) -> List:
        """Initialize tools for the agent.
        
        Returns:
            List of tools
        """
        tools = []
        
        # File Operations
        file_ops = FileOperations(base_path=self.project_path)
        tools.append(file_ops)
        
        # SpringBoot Analyzer
        analyzer = SpringBootAnalyzer(project_path=self.project_path)
        tools.append(analyzer)
        
        # Code Executor (for running tests)
        executor = CodeExecutor(
            project_path=self.project_path,
            sandbox_enabled=self.config.settings.sandbox_enabled,
            timeout=self.config.settings.execution_timeout
        )
        tools.append(executor)
        
        return tools
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI agent.
        
        Returns:
            CrewAI Agent instance
        """
        agent_config = self.config.get_agent_definition("code_reviewer")
        
        agent = Agent(
            role=agent_config["role"],
            goal=agent_config["goal"],
            backstory=agent_config["backstory"],
            verbose=agent_config.get("verbose", True),
            allow_delegation=agent_config.get("allow_delegation", True),
            tools=self.tools,
            llm=self.llm,
            max_iter=agent_config.get("max_iterations", 5)
        )
        
        self.logger.info(f"Code Reviewer Agent created for project: {self.project_path}")
        
        return agent
    
    def create_task(
        self,
        code_changes: str,
        context: Optional[List[Task]] = None
    ) -> Task:
        """Create a code review task for the agent.
        
        Args:
            code_changes: Description of code changes
            context: Optional context from previous tasks
            
        Returns:
            CrewAI Task instance
        """
        task_config = self.config.get_task_definition("review_code")
        
        description = task_config["description"].format(
            code_changes=code_changes,
            project_path=self.project_path
        )
        
        task = Task(
            description=description,
            expected_output=task_config["expected_output"],
            agent=self.agent,
            context=context
        )
        
        return task
    
    def review_code(
        self,
        code_changes: str,
        implementation_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Review code changes.
        
        Args:
            code_changes: Description or list of code changes
            implementation_context: Context from implementation
            
        Returns:
            Review results
        """
        self.logger.agent_action("CodeReviewer", "Reviewing code", code_changes[:100])
        
        # Create and execute task
        task = self.create_task(code_changes)
        
        try:
            out = task.execute_sync(agent=self.agent)
            result = out.raw if hasattr(out, "raw") else str(out)
            
            self.logger.agent_action("CodeReviewer", "Review completed")
            
            return {
                "success": True,
                "review": result,
                "agent": "code_reviewer"
            }
        except Exception as e:
            self.logger.error(f"Code review failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "agent": "code_reviewer"
            }
    
    def get_agent(self) -> Agent:
        """Get the CrewAI agent instance.
        
        Returns:
            Agent instance
        """
        return self.agent
