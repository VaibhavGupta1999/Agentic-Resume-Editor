from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from ..graph.graph_builder import build_graph
from ..graph.state import AgentState

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    conversation_history: List[Dict[str, str]]
    resume_text: Optional[str] = None
    agent_mode: bool = False  # Accept agent_mode from frontend
    # NEW: Sidebar configuration (optional)
    target_company: Optional[str] = None
    job_description: Optional[str] = None
    target_language: Optional[str] = None

@router.post("/")
async def chat(request: ChatRequest):
    graph = build_graph()
    
    # Initialize state with new fields
    initial_state = AgentState(
        resume_text=request.resume_text or "",
        current_resume_text=request.resume_text or "", # Initialize current resume
        parsed_resume={},
        conversation_history=request.conversation_history + [{"role": "user", "content": request.message}],
        job_description=request.job_description or None,  # Use sidebar JD if provided
        company_name=request.target_company or None,  # Use sidebar company if provided
        target_language=request.target_language or None,  # Use sidebar language if provided
        current_version_id=None,
        changes=[],
        agent_outputs={},
        final_answer=None,
        last_agent_used=None,
        full_agent_trace=[],
        version_history=[],
        manager_decision=None,
        resume_json=None,
        agent_mode=request.agent_mode  # Use agent_mode from request
    )
    
    # Run the graph
    result = graph.invoke(initial_state)
    
    # Save to Firebase (optional - works offline if Firebase not configured)
    try:
        from ..utils.firebase_manager import FirebaseManager
        firebase = FirebaseManager()
        
        # Save conversation
        user_id = "default_user"  # In production, get from auth
        conversation_id = "default_conversation"
        firebase.save_conversation(user_id, conversation_id, {
            "role": "user",
            "content": request.message
        })
        firebase.save_conversation(user_id, conversation_id, {
            "role": "assistant",
            "content": result.get("final_answer", ""),
            "agent_trace": result.get("full_agent_trace", [])
        })
        
        # Save resume version if changed
        if result.get("current_resume_text"):
            version_id = firebase.save_resume_version(user_id, "default_resume", {
                "resume_text": result.get("current_resume_text", ""),
                "changes": result.get("changes", []),
                "created_by": "agent"
            })
    except Exception as e:
        print(f"Firebase save failed (continuing without it): {e}")
    
    return {
        "response": result.get("final_answer", "No response generated."),
        "manager_decision": result.get("manager_decision", {}),
        "agent_trace": result.get("full_agent_trace", []),
        "current_resume": result.get("current_resume_text", ""),
        "changes": result.get("changes", []),
        "agent_mode": result.get("agent_mode", False)
    }

