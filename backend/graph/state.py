from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict):
    resume_text: str
    parsed_resume: Dict[str, Any]
    conversation_history: List[Dict[str, str]]  # List of messages
    job_description: Optional[str]
    company_name: Optional[str]
    target_language: Optional[str]
    current_version_id: Optional[str]
    changes: List[str]
    agent_outputs: Dict[str, Any]
    final_answer: Optional[str]
    
    # New fields
    current_resume_text: str
    last_agent_used: Optional[str]
    full_agent_trace: List[Dict[str, Any]]
    version_history: List[str]
    manager_decision: Optional[Dict[str, Any]]
    
    # PDF and Chat Mode fields
    resume_json: Optional[Dict[str, Any]]
    agent_mode: bool
