"""Version Control Agent - Manages Git operations."""

from typing import List, Optional, Dict, Any
from crewai import Agent, Task

from ..utils.config import get_config
from ..utils.logger import get_logger
from ..utils.llm import create_llm
from ..tools.git_operations import GitOperations
from ..tools.file_operations import FileOperations


class VersionControlAgent:
    """Agent responsible for managing Git operations."""
    
    def __init__(self, project_path: str):
        """Initialize Version Control Agent.
        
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
        
        # Git Operations
        git_ops = GitOperations(repo_path=self.project_path)
        tools.append(git_ops)
        
        # File Operations (for reading changes)
        file_ops = FileOperations(base_path=self.project_path)
        tools.append(file_ops)
        
        return tools
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI agent.
        
        Returns:
            CrewAI Agent instance
        """
        agent_config = self.config.get_agent_definition("version_control")
        
        agent = Agent(
            role=agent_config["role"],
            goal=agent_config["goal"],
            backstory=agent_config["backstory"],
            verbose=agent_config.get("verbose", True),
            allow_delegation=agent_config.get("allow_delegation", False),
            tools=self.tools,
            llm=self.llm,
            max_iter=agent_config.get("max_iterations", 3)
        )
        
        self.logger.info(f"Version Control Agent created for project: {self.project_path}")
        
        return agent
    
    def create_task(
        self,
        changes: str,
        branch_name: str = "main",
        context: Optional[List[Task]] = None
    ) -> Task:
        """Create a version control task for the agent.
        
        Args:
            changes: Description of changes
            branch_name: Target branch name
            context: Optional context from previous tasks
            
        Returns:
            CrewAI Task instance
        """
        task_config = self.config.get_task_definition("commit_changes")
        
        description = task_config["description"].format(
            changes=changes,
            project_path=self.project_path,
            branch_name=branch_name
        )
        
        task = Task(
            description=description,
            expected_output=task_config["expected_output"],
            agent=self.agent,
            context=context
        )
        
        return task
    
    def prepare_commit(
        self,
        changes: str,
        branch_name: Optional[str] = None,
        fix_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Prepare changes for commit.
        
        Args:
            changes: Description of changes
            branch_name: Target branch name
            fix_context: Context from bug fixes
            
        Returns:
            Commit preparation results
        """
        if branch_name is None:
            branch_name = self.config.get_project_config().git_default_branch
        
        self.logger.agent_action("VersionControl", "Preparing commit", branch_name)
        
        # Create and execute task
        task = self.create_task(changes, branch_name)
        
        try:
            out = task.execute_sync(agent=self.agent)
            result = out.raw if hasattr(out, "raw") else str(out)
            
            self.logger.agent_action("VersionControl", "Commit prepared")
            
            return {
                "success": True,
                "commit_info": result,
                "agent": "version_control",
                "requires_approval": True
            }
        except Exception as e:
            self.logger.error(f"Commit preparation failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "agent": "version_control"
            }
    
    def execute_commit(
        self,
        commit_message: str,
        files_to_stage: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Execute the actual commit.
        
        Args:
            commit_message: Commit message
            files_to_stage: Specific files to stage (or None for all)
            
        Returns:
            Commit execution results
        """
        self.logger.agent_action("VersionControl", "Executing commit")
        
        try:
            git_tool = GitOperations(repo_path=self.project_path)
            
            # Stage files
            if files_to_stage:
                stage_result = git_tool._run("stage", files=files_to_stage)
            else:
                stage_result = git_tool._run("stage", all_files=True)
            
            if not stage_result.get("success"):
                return stage_result
            
            # Commit changes
            project_config = self.config.get_project_config()
            commit_result = git_tool._run(
                "commit",
                message=commit_message,
                author_name=project_config.git_user_name,
                author_email=project_config.git_user_email
            )
            
            if commit_result.get("success"):
                self.logger.agent_action("VersionControl", "Commit successful", 
                                       commit_result.get("commit_hash", ""))
            
            return commit_result
            
        except Exception as e:
            self.logger.error(f"Commit execution failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_agent(self) -> Agent:
        """Get the CrewAI agent instance.
        
        Returns:
            Agent instance
        """
        return self.agent
