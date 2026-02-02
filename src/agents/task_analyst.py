"""Task Analyst Agent - Analyzes and clarifies software requirements."""

from typing import List, Optional, Dict, Any
from crewai import Agent, Task

from ..utils.config import get_config
from ..utils.logger import get_logger
from ..utils.llm import create_llm
from ..tools.springboot_analyzer import SpringBootAnalyzer
from ..tools.file_operations import FileOperations


class TaskAnalystAgent:
    """Agent responsible for analyzing and clarifying software requirements."""
    
    def __init__(self, project_path: str):
        """Initialize Task Analyst Agent.
        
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
        
        # SpringBoot Analyzer
        analyzer = SpringBootAnalyzer(project_path=self.project_path)
        tools.append(analyzer)
        
        # File Operations
        file_ops = FileOperations(base_path=self.project_path)
        tools.append(file_ops)
        
        return tools
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI agent.
        
        Returns:
            CrewAI Agent instance
        """
        agent_config = self.config.get_agent_definition("task_analyst")
        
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
        
        self.logger.info(f"Task Analyst Agent created for project: {self.project_path}")
        
        return agent
    
    def create_task(
        self,
        task_description: str,
        context: Optional[List[Task]] = None
    ) -> Task:
        """Create an analysis task for the agent.
        
        Args:
            task_description: Description of the task to analyze
            context: Optional context from previous tasks
            
        Returns:
            CrewAI Task instance
        """
        task_config = self.config.get_task_definition("analyze_task")
        
        description = task_config["description"].format(
            task_description=task_description
        )
        
        task = Task(
            description=description,
            expected_output=task_config["expected_output"],
            agent=self.agent,
            context=context
        )
        
        return task
    
    def analyze_requirements(
        self,
        requirements: str,
        additional_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Analyze software requirements.
        
        Args:
            requirements: Requirements description
            additional_context: Additional context for analysis
            
        Returns:
            Analysis results
        """
        self.logger.agent_action("TaskAnalyst", "Analyzing requirements", requirements[:100])
        
        # Create and execute task
        task = self.create_task(requirements)
        
        try:
            out = task.execute_sync(agent=self.agent)
            result = out.raw if hasattr(out, "raw") else str(out)
            
            self.logger.agent_action("TaskAnalyst", "Analysis completed")
            
            return {
                "success": True,
                "analysis": result,
                "agent": "task_analyst"
            }
        except Exception as e:
            self.logger.error(f"Task analysis failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "agent": "task_analyst"
            }
    
    def get_agent(self) -> Agent:
        """Get the CrewAI agent instance.
        
        Returns:
            Agent instance
        """
        return self.agent
