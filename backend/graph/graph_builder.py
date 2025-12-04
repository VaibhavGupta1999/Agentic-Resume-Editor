from langgraph.graph import StateGraph, END
from .state import AgentState
from .router_node import router_node
from .agents.manager_agent import manager_agent
from .agents.company_agent import company_agent
from .agents.jd_agent import jd_agent
from .agents.translation_agent import translation_agent
from .agents.section_agent import section_agent

def build_graph():
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("manager_agent", manager_agent)
    workflow.add_node("company_agent", company_agent)
    workflow.add_node("jd_agent", jd_agent)
    workflow.add_node("translation_agent", translation_agent)
    workflow.add_node("section_agent", section_agent)
    
    # We need a final response node to format the output
    def final_response(state: AgentState):
        # Don't override if final_answer already set by manager
        if state.get("final_answer"):
            return {}
        return {"final_answer": "Processing complete."}
    
    workflow.add_node("final_response", final_response)

    # Define edges
    # Start -> Manager Agent
    workflow.set_entry_point("manager_agent")
    
    # Manager Agent -> Router (Conditional)
    workflow.add_conditional_edges(
        "manager_agent",
        router_node,
        {
        "company_agent": "company_agent",
        "jd_agent": "jd_agent",
        "translation_agent": "translation_agent",
        "section_agent": "section_agent",
        "final_response": "final_response"
        }
    )
    
    # Edges from agents to final response
    # In a more complex flow, agents might loop back to manager or router
    workflow.add_edge("company_agent", "final_response")
    workflow.add_edge("jd_agent", "final_response")
    workflow.add_edge("translation_agent", "final_response")
    workflow.add_edge("section_agent", "final_response")
    workflow.add_edge("final_response", END)

    return workflow.compile()
