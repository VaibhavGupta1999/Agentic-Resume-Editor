from typing import Literal
from .state import AgentState

def router_node(state: AgentState) -> Literal["company_agent", "jd_agent", "translation_agent", "section_agent", "final_response"]:
    """
    Router node that reads the Manager Agent's decision and routes accordingly.
    """
    # Get the manager's decision from state
    manager_decision = state.get("manager_decision", {})
    next_agent = manager_decision.get("next_agent", "final_response")
    
    # Validate the next agent
    valid_agents = ["company_agent", "jd_agent", "translation_agent", "section_agent", "final_response"]
    
    if next_agent in valid_agents:
        return next_agent
    else:
        return "final_response"
