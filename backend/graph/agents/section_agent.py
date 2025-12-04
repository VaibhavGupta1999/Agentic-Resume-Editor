from typing import Dict, Any
from ..state import AgentState
from ..tools.section_tool import section_enhancement_tool
from ...utils.llm_client import LLMClient

def section_agent(state: AgentState) -> Dict[str, Any]:
    """
    Agent to enhance or modify specific resume sections.
    """
    # Get the user's message from conversation history
    user_message = state["conversation_history"][-1]["content"] if state["conversation_history"] else ""
    
    llm = LLMClient()
    current_resume = state.get("current_resume_text", "") or state.get("resume_text", "")
    
    prompt = f"""
    The user wants to modify their resume. Here's what they said:
    "{user_message}"
    
    Current Resume:
    {current_resume}
    
    Instructions:
    1. If the user specifies a SPECIFIC change (e.g., "change GPA to 9", "update phone number to X"), make ONLY that exact change.
    2. If the user asks to enhance/improve a section, rewrite that section for better impact.
    3. Return ONLY the updated resume text. No explanations, no commentary, no extra words.
    
    Return the modified resume:
    """
    
    enhanced_text = llm.run(prompt, system_message="You are a precise resume editor. Make only the requested changes. Return only the resume text.")
    
    return {
        "final_answer": "✅ Updated your resume! Check the changes on the right.",
        "agent_outputs": {
            "section_agent": {
                "enhanced_text": enhanced_text
            }
        },
        "current_resume_text": enhanced_text,
        "changes": state.get("changes", []) + ["Modified specific section"],
        "full_agent_trace": state.get("full_agent_trace", []) + [{"agent": "section_agent", "output": {"enhanced_text": enhanced_text}}]
    }
