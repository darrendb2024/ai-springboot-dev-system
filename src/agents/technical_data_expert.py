"""Technical Data Expert Agent – MongoDB schema design for slot game systems."""

from typing import List, Optional, Dict, Any
from crewai import Agent, Task

from ..utils.config import get_config
from ..utils.logger import get_logger
from ..utils.llm import create_llm
from ..tools.springboot_analyzer import SpringBootAnalyzer
from ..tools.file_operations import FileOperations


class TechnicalDataExpertAgent:
    """Agent responsible for analyzing and designing MongoDB schemas for slot game systems."""

    def __init__(self, project_path: str):
        """Initialize Technical Data Expert Agent.

        Args:
            project_path: Path to the target project
        """
        self.config = get_config()
        self.logger = get_logger()
        self.project_path = project_path

        self.llm = self._initialize_llm()
        self.tools = self._initialize_tools()
        self.agent = self._create_agent()

    def _initialize_llm(self):
        """Initialize the LLM for the agent."""
        return create_llm(self.config.get_llm_config())

    def _initialize_tools(self) -> List:
        """Initialize tools (project analyzer, file ops) for schema context."""
        tools = []
        analyzer = SpringBootAnalyzer(project_path=self.project_path)
        tools.append(analyzer)
        file_ops = FileOperations(base_path=self.project_path)
        tools.append(file_ops)
        return tools

    def _create_agent(self) -> Agent:
        """Create the CrewAI agent from config."""
        agent_config = self.config.get_agent_definition("technical_data_expert")
        agent = Agent(
            role=agent_config["role"],
            goal=agent_config["goal"],
            backstory=agent_config["backstory"],
            verbose=agent_config.get("verbose", True),
            allow_delegation=agent_config.get("allow_delegation", True),
            tools=self.tools,
            llm=self.llm,
            max_iter=agent_config.get("max_iterations", 10),
        )
        self.logger.info(
            f"Technical Data Expert Agent created for project: {self.project_path}"
        )
        return agent

    def create_task(
        self,
        task_description: str,
        context: Optional[List[Task]] = None,
    ) -> Task:
        """Create a schema design task for the agent."""
        task_config = self.config.get_task_definition("design_slot_game_schema")
        description = task_config["description"].format(
            task_description=task_description,
            project_path=self.project_path,
        )
        task = Task(
            description=description,
            expected_output=task_config["expected_output"],
            agent=self.agent,
            context=context,
        )
        return task

    def design_schema(
        self,
        requirements: str,
        additional_context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Analyze and design MongoDB schema for a slot game system.

        Args:
            requirements: Task or requirements description (e.g. slot game, MongoDB).
            additional_context: Optional extra context.

        Returns:
            Dict with success, schema_design (text), agent.
        """
        self.logger.agent_action(
            "TechnicalDataExpert",
            "Designing MongoDB schema for slot game",
            requirements[:100],
        )
        task = self.create_task(requirements)
        try:
            out = task.execute_sync(agent=self.agent)
            result = out.raw if hasattr(out, "raw") else str(out)
            self.logger.agent_action("TechnicalDataExpert", "Schema design completed")
            return {
                "success": True,
                "schema_design": result,
                "agent": "technical_data_expert",
            }
        except Exception as e:
            self.logger.error(f"Schema design failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "agent": "technical_data_expert",
            }

    def get_agent(self) -> Agent:
        """Return the CrewAI agent instance."""
        return self.agent
