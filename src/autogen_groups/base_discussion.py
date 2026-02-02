"""Base discussion group class for AutoGen conversations."""

from typing import List, Dict, Any, Optional
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
import autogen

from ..utils.config import get_config
from ..utils.logger import get_logger

# DeepSeek pricing per 1k tokens (input, output) — avoids "Model deepseek-chat is not found" warning
# from AutoGen's cost calculation. Source: https://api-docs.deepseek.com/quick_start/pricing/
_DEEPSEEK_PRICE_PER_1K = (0.00028, 0.00042)  # USD: ~$0.28/1M input, ~$0.42/1M output


class BaseDiscussionGroup:
    """Base class for AutoGen discussion groups."""
    
    def __init__(self, name: str, max_rounds: int = 10):
        """Initialize discussion group.
        
        Args:
            name: Name of the discussion group
            max_rounds: Maximum number of discussion rounds
        """
        self.name = name
        self.max_rounds = max_rounds
        self.config = get_config()
        self.logger = get_logger()
        
        # LLM configuration
        self.llm_config = self._get_llm_config()
        
        # Participants
        self.agents: List[AssistantAgent] = []
        self.user_proxy: Optional[UserProxyAgent] = None
        
        # Group chat
        self.group_chat: Optional[GroupChat] = None
        self.manager: Optional[GroupChatManager] = None
    
    def _get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration for AutoGen.
        
        Returns:
            LLM configuration dictionary
        """
        llm_conf = self.config.get_llm_config()
        
        if llm_conf.provider == "openai":
            return {
                "model": llm_conf.model_name,
                "api_key": llm_conf.api_key,
                "temperature": llm_conf.temperature,
            }
        elif llm_conf.provider == "anthropic":
            return {
                "model": llm_conf.model_name,
                "api_key": llm_conf.api_key,
                "temperature": llm_conf.temperature,
                "base_url": "https://api.anthropic.com/v1",
            }
        elif llm_conf.provider == "deepseek":
            self._register_deepseek_model_for_autogen_cost(llm_conf.model_name)
            return {
                "model": llm_conf.model_name,
                "api_key": llm_conf.api_key,
                "temperature": llm_conf.temperature,
                "base_url": "https://api.deepseek.com",
            }
        else:
            raise ValueError(
                f"Unsupported LLM provider: {llm_conf.provider}. "
                "Use openai, anthropic, or deepseek."
            )

    def _register_deepseek_model_for_autogen_cost(self, model_name: str) -> None:
        """Register DeepSeek model in AutoGen's OAI_PRICE1K to avoid 'Model X is not found' warning.
        AutoGen uses this dict only for cost estimation; the API call works regardless."""
        try:
            from autogen.oai.openai_utils import OAI_PRICE1K
            if model_name not in OAI_PRICE1K:
                OAI_PRICE1K[model_name] = _DEEPSEEK_PRICE_PER_1K
        except Exception as e:
            self.logger.debug("Could not register DeepSeek in AutoGen price list: %s", e)
    
    def create_agent(
        self,
        name: str,
        system_message: str,
        description: Optional[str] = None
    ) -> AssistantAgent:
        """Create an AutoGen agent.
        
        Args:
            name: Agent name
            system_message: System message defining agent's role
            description: Agent description
            
        Returns:
            AutoGen AssistantAgent
        """
        agent = AssistantAgent(
            name=name,
            system_message=system_message,
            llm_config=self.llm_config,
            description=description
        )
        
        self.agents.append(agent)
        self.logger.info(f"Created AutoGen agent: {name}")
        
        return agent
    
    def create_user_proxy(
        self,
        name: str = "User_Proxy",
        human_input_mode: str = "NEVER"
    ) -> UserProxyAgent:
        """Create a user proxy agent.
        
        Args:
            name: Proxy name
            human_input_mode: Human input mode (ALWAYS, TERMINATE, NEVER)
            
        Returns:
            UserProxyAgent
        """
        self.user_proxy = UserProxyAgent(
            name=name,
            human_input_mode=human_input_mode,
            max_consecutive_auto_reply=0,
            code_execution_config=False
        )
        
        self.logger.info(f"Created user proxy: {name}")
        
        return self.user_proxy
    
    def setup_group_chat(
        self,
        speaker_selection_method: str = "round_robin"
    ) -> GroupChatManager:
        """Setup group chat with all agents.
        
        Args:
            speaker_selection_method: Method for selecting next speaker
            
        Returns:
            GroupChatManager
        """
        if not self.agents:
            raise ValueError("No agents added to discussion group")
        
        all_agents = self.agents.copy()
        if self.user_proxy:
            all_agents.append(self.user_proxy)
        
        self.group_chat = GroupChat(
            agents=all_agents,
            messages=[],
            max_round=self.max_rounds,
            speaker_selection_method=speaker_selection_method
        )
        
        self.manager = GroupChatManager(
            groupchat=self.group_chat,
            llm_config=self.llm_config
        )
        
        self.logger.info(f"Setup group chat with {len(all_agents)} participants")
        
        return self.manager
    
    def start_discussion(
        self,
        initial_message: str,
        problem: Optional[str] = None
    ) -> Dict[str, Any]:
        """Start a discussion in the group.
        
        Args:
            initial_message: Initial message to start discussion
            problem: Problem statement
            
        Returns:
            Discussion results
        """
        if not self.manager:
            raise ValueError("Group chat not setup. Call setup_group_chat() first")
        
        self.logger.agent_action(self.name, "Starting discussion", initial_message[:100])
        
        try:
            # Start the conversation
            if self.user_proxy:
                self.user_proxy.initiate_chat(
                    self.manager,
                    message=initial_message,
                    problem=problem
                )
            else:
                # Use first agent to initiate
                self.agents[0].initiate_chat(
                    self.manager,
                    message=initial_message
                )
            
            # Extract discussion results
            messages = self.group_chat.messages
            
            result = {
                "success": True,
                "messages": messages,
                "message_count": len(messages),
                "participants": [agent.name for agent in self.agents],
                "summary": self._summarize_discussion(messages)
            }
            
            self.logger.agent_action(self.name, "Discussion completed", 
                                   f"{len(messages)} messages")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Discussion failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _summarize_discussion(self, messages: List[Dict[str, Any]]) -> str:
        """Summarize the discussion.
        
        Args:
            messages: Discussion messages
            
        Returns:
            Summary string
        """
        if not messages:
            return "No messages in discussion"
        
        # Extract key points
        summary_parts = []
        summary_parts.append(f"Discussion involved {len(set(m.get('name', 'Unknown') for m in messages))} participants")
        summary_parts.append(f"Total messages: {len(messages)}")
        
        # Get last message as conclusion
        if messages:
            last_msg = messages[-1]
            summary_parts.append(f"Final conclusion by {last_msg.get('name', 'Unknown')}")
        
        return ". ".join(summary_parts)
    
    def reset(self):
        """Reset the discussion group."""
        if self.group_chat:
            self.group_chat.messages = []
        self.logger.info(f"Reset discussion group: {self.name}")
