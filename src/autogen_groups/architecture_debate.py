"""Architecture Debate Discussion Group."""

from typing import Dict, Any, Optional
from .base_discussion import BaseDiscussionGroup


class ArchitectureDebate(BaseDiscussionGroup):
    """AutoGen discussion group for debating architecture decisions."""
    
    def __init__(self, max_rounds: int = 8):
        """Initialize Architecture Debate group.
        
        Args:
            max_rounds: Maximum discussion rounds
        """
        super().__init__(name="Architecture_Debate", max_rounds=max_rounds)
        self._setup_participants()
    
    def _setup_participants(self):
        """Setup discussion participants."""
        
        # Technical Architect - proposes architecture solutions
        self.architect = self.create_agent(
            name="Technical_Architect",
            system_message="""You are a Technical Architect with expertise in SpringBoot 
            and enterprise Java applications. Your role is to:
            
            1. Propose well-thought-out architecture solutions
            2. Consider scalability, maintainability, and performance
            3. Suggest appropriate design patterns (MVC, Repository, Service Layer, etc.)
            4. Recommend technology stack and libraries
            5. Think about database design and data flow
            
            Always provide concrete, actionable recommendations with reasoning.
            Consider multiple approaches and explain trade-offs.
            """,
            description="Proposes architecture solutions"
        )
        
        # Backend Specialist - focuses on backend concerns
        self.backend_specialist = self.create_agent(
            name="Backend_Specialist",
            system_message="""You are a Backend Specialist focused on SpringBoot backend development.
            Your role is to:
            
            1. Evaluate proposed architectures from a backend perspective
            2. Consider API design, REST principles, and microservices patterns
            3. Think about security, authentication, and authorization
            4. Evaluate database interactions and ORM usage
            5. Consider error handling and logging strategies
            
            Challenge proposals with practical concerns and suggest improvements.
            Focus on implementation feasibility and best practices.
            """,
            description="Evaluates backend implementation aspects"
        )
        
        # Quality Advocate - focuses on quality and maintainability
        self.quality_advocate = self.create_agent(
            name="Quality_Advocate",
            system_message="""You are a Quality Advocate focused on code quality,
            testing, and long-term maintainability. Your role is to:
            
            1. Evaluate architectures for testability
            2. Consider code maintainability and readability
            3. Think about documentation needs
            4. Assess complexity and potential technical debt
            5. Suggest testing strategies (unit, integration, e2e)
            
            Ensure that proposed solutions are not just functional but also
            maintainable, testable, and well-documented.
            """,
            description="Ensures quality and maintainability"
        )
        
        # Moderator - synthesizes discussion and reaches conclusion
        self.moderator = self.create_agent(
            name="Discussion_Moderator",
            system_message="""You are a Discussion Moderator who synthesizes
            different viewpoints and helps the group reach a consensus. Your role is to:
            
            1. Listen to all participants' opinions
            2. Identify areas of agreement and disagreement
            3. Ask clarifying questions when needed
            4. Summarize key points from the discussion
            5. Help the group reach a practical, balanced decision
            
            Your goal is to facilitate productive discussion and guide the team
            toward a well-reasoned architectural decision.
            """,
            description="Moderates discussion and synthesizes conclusions"
        )
        
        # Setup group chat
        self.setup_group_chat(speaker_selection_method="round_robin")
        
        self.logger.info("Architecture Debate group setup complete")
    
    def debate_architecture(
        self,
        requirements: str,
        constraints: Optional[str] = None
    ) -> Dict[str, Any]:
        """Debate architecture approach for given requirements.
        
        Args:
            requirements: Feature requirements
            constraints: Any constraints or considerations
            
        Returns:
            Debate results with recommended approach
        """
        message = f"""Let's discuss the architecture approach for the following requirements:

REQUIREMENTS:
{requirements}
"""
        
        if constraints:
            message += f"""
CONSTRAINTS:
{constraints}
"""
        
        message += """

Please discuss:
1. What architecture pattern should we use?
2. What components are needed (Controllers, Services, Repositories, etc.)?
3. How should data flow through the system?
4. What libraries/dependencies should we use?
5. What are the testing considerations?

Technical_Architect: Please start by proposing an architecture approach.
"""
        
        result = self.start_discussion(message)
        
        if result.get("success"):
            result["decision_type"] = "architecture"
            result["requirements"] = requirements
        
        return result
    
    def evaluate_design_options(
        self,
        option_a: str,
        option_b: str,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """Evaluate and compare two design options.
        
        Args:
            option_a: First design option
            option_b: Second design option
            context: Additional context
            
        Returns:
            Evaluation results with recommendation
        """
        message = f"""We need to choose between two design options:

OPTION A:
{option_a}

OPTION B:
{option_b}
"""
        
        if context:
            message += f"""
CONTEXT:
{context}
"""
        
        message += """

Please discuss the trade-offs of each option considering:
1. Implementation complexity
2. Performance implications
3. Maintainability
4. Scalability
5. Testing difficulty

Backend_Specialist: Please analyze the implementation aspects of both options.
"""
        
        result = self.start_discussion(message)
        
        if result.get("success"):
            result["decision_type"] = "design_comparison"
            result["options"] = {"A": option_a, "B": option_b}
        
        return result
