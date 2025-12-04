from typing import Dict, Any
from ..state import AgentState
from ..tools.translation_tool import translation_tool
from ...utils.llm_client import LLMClient

def translation_agent(state: AgentState) -> Dict[str, Any]:
    """
    Agent to translate resume.
    """
    target_lang = state.get("target_language")
    if not target_lang:
        manager_decision = state.get("manager_decision", {})
        if manager_decision.get("args", {}).get("language"):
            target_lang = manager_decision["args"]["language"]
        else:
            return {"final_answer": "Please provide a target language."}

    llm = LLMClient()
    current_resume = state.get("current_resume_text", "") or state.get("resume_text", "")
    
    prompt = f"""
    Translate the following resume to {target_lang}. Maintain professional formatting.
    
    Resume:
    {current_resume}
    """
    
    translated_text = llm.run(prompt, system_message=f"You are a professional translator for {target_lang}.")
    
    return {
        "final_answer": f"✅ Translated your resume to {target_lang}! Check the preview on the right.",
        "agent_outputs": {
            "translation_agent": {
                "translated_text": translated_text,
                "language": target_lang
            }
        },
        "current_resume_text": translated_text,
        "changes": state.get("changes", []) + [f"Translated to {target_lang}"],
        "full_agent_trace": state.get("full_agent_trace", []) + [{"agent": "translation_agent", "output": {"translated_text": translated_text}}]
    }
