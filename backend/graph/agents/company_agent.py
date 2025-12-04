from typing import Dict, Any
from ..state import AgentState
from ..tools.company_tool import company_research_tool
from ...utils.llm_client import LLMClient

def company_agent(state: AgentState) -> Dict[str, Any]:
    """
    Agent to optimize resume based on company culture.
    """
    company_name = state.get("company_name")
    if not company_name:
        # Try to infer company name from manager decision or args
        manager_decision = state.get("manager_decision", {})
        if manager_decision.get("args", {}).get("company_name"):
            company_name = manager_decision["args"]["company_name"]
        else:
            return {"final_answer": "Please provide a company name for optimization."}

    # Research company
    research_data = company_research_tool(company_name)
    
    # Use LLM to rewrite resume
    llm = LLMClient()
    current_resume = state.get("current_resume_text", "") or state.get("resume_text", "")
    
    prompt = f"""
    Optimize the following resume for {company_name}.
    
    Company Research:
    {research_data}
    
    Resume:
    {current_resume}
    
    IMPORTANT: Return ONLY the optimized resume text. Do not add any commentary, explanations, or extra text.
    Just return the resume itself in its final form.
    """
    
    optimized_resume = llm.run(prompt, system_message=f"You are an expert resume optimizer. Return only the resume text, nothing else.")
    
    return {
        "final_answer": f"✅ Optimized your resume for {company_name}! Check the preview on the right.",
        "agent_outputs": {
            "company_agent": {
                "research": research_data,
                "optimized_resume": optimized_resume
            }
        },
        "current_resume_text": optimized_resume,
        "changes": state.get("changes", []) + [f"Optimized for {company_name}"],
        "full_agent_trace": state.get("full_agent_trace", []) + [{"agent": "company_agent", "output": {"optimized_resume": optimized_resume}}]
    }
