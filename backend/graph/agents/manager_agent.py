from typing import Dict, Any
import json
from ...utils.llm_client import LLMClient
from ..state import AgentState

class ManagerAgent:
    """
    Manager Agent: Handles both normal chat and agent task routing.
    """
    
    def __init__(self):
        self.llm = LLMClient()
        self.agent_mode = False
    
    def normal_chat(self, message: str, state: AgentState) -> Dict[str, Any]:
        """
        Handle normal conversational chat.
        Detects if user wants to switch to agent mode.
        """
        # Check if user wants to switch modes
        switch_keywords = ["go to agent mode", "start agent mode", "agent mode", 
                          "edit my resume", "i want to edit", "help me optimize"]
        
        message_lower = message.lower()
        should_switch = any(keyword in message_lower for keyword in switch_keywords)
        
        if should_switch:
            return {
                "final_answer": "Switching to Agent Mode! Now I can help you optimize your resume using specialist agents. What would you like me to do? (e.g., 'Tailor for Google', 'Analyze job description', 'Translate to Spanish')",
                "agent_mode": True,
                "manager_decision": {
                    "thought": "User requested agent mode activation",
                    "next_agent": "final_response",
                    "args": {}
                }
            }
        
        # Normal chat response
        system_prompt = """You are a helpful resume assistant. Give SHORT, CONCISE answers (2-3 sentences max).
        Be friendly but brief. If the user wants specific resume optimization, suggest they say 'Go to Agent Mode'."""
        
        response = self.llm.run(message, system_message=system_prompt)
        
        return {
            "final_answer": response,
            "agent_mode": False,
            "manager_decision": {
                "thought": "Normal chat mode response",
                "next_agent": "final_response",
                "args": {}
            }
        }
    
    def analyze_intent(self, message: str, state: AgentState) -> Dict[str, Any]:
        """
        Analyze user intent and decide which agent to route to.
        Only called in agent mode.
        """
        current_resume = state.get("current_resume_text", "")
        
        system_prompt = """You are the Manager Agent for a Resume AI system. 
        Your goal is to analyze the user's request and decide which specialized agent should handle it.
        
        Available Agents:
        1. company_agent: Optimizes resume for a specific target company.
        2. jd_agent: Optimizes resume for a specific job description.
        3. translation_agent: Translates the resume to another language.
        4. section_agent: Improves specific sections of the resume.
        5. final_response: If the user is just saying hello, asking a general question, or if the task is complete.
        
        Output a JSON object with the following structure:
        {
            "thought": "Reasoning for your decision...",
            "next_agent": "agent_name",
            "args": { ... arguments for the agent ... }
        }
        
        Example:
        User: "Tailor my resume for Google."
        Output:
        {
            "thought": "User wants to target a specific company (Google).",
            "next_agent": "company_agent",
            "args": {"company_name": "Google"}
        }
        """
        
        prompt = f"""
        User Request: {message}
        Current Resume Length: {len(current_resume)} chars
        
        Decide the next step.
        """
        
        response = self.llm.run(prompt, system_message=system_prompt)
        
        try:
            # Attempt to parse JSON with enhanced cleaning
            cleaned_response = response.strip()
            
            # Remove markdown code blocks
            if cleaned_response.startswith("```json"):
                cleaned_response = cleaned_response[7:]
            elif cleaned_response.startswith("```"):
                cleaned_response = cleaned_response[3:]
            
            if cleaned_response.endswith("```"):
                cleaned_response = cleaned_response[:-3]
            
            cleaned_response = cleaned_response.strip()
            
            # Try to extract JSON if embedded in text
            import re
            json_match = re.search(r'\{[^{}]*"thought"[^{}]*"next_agent"[^{}]*\}', cleaned_response, re.DOTALL)
            if json_match:
                cleaned_response = json_match.group(0)
            
            decision = json.loads(cleaned_response)
            
            # Validate required fields
            if "next_agent" not in decision:
                raise ValueError("Missing next_agent field")
            if "thought" not in decision:
                decision["thought"] = "Agent routing decision"
            if "args" not in decision:
                decision["args"] = {}
                
        except (json.JSONDecodeError, ValueError) as e:
            # Enhanced fallback: Try to extract intent from the response
            print(f"JSON parsing failed: {e}. Response: {response[:200]}")
            
            # Try keyword-based fallback
            response_lower = response.lower()
            
            if any(word in response_lower for word in ["company", "google", "microsoft", "amazon", "target"]):
                decision = {
                    "thought": f"Detected company optimization intent from response",
                    "next_agent": "company_agent",
                    "args": {}
                }
            elif any(word in response_lower for word in ["job description", "jd", "match", "requirements"]):
                decision = {
                    "thought": f"Detected JD matching intent from response",
                    "next_agent": "jd_agent",
                    "args": {}
                }
            elif any(word in response_lower for word in ["translate", "language", "spanish", "french", "german"]):
                decision = {
                    "thought": f"Detected translation intent from response",
                    "next_agent": "translation_agent",
                    "args": {}
                }
            elif any(word in response_lower for word in ["section", "summary", "experience", "education", "skills", "modify", "change", "update", "edit"]):
                decision = {
                    "thought": f"Detected section editing intent from response",
                    "next_agent": "section_agent",
                    "args": {}
                }
            else:
                # Ultimate fallback
                decision = {
                    "thought": "Failed to parse LLM response, defaulting to final response.",
                    "next_agent": "final_response",
                    "args": {}
                }
        
        return decision
    
    def run(self, state: AgentState) -> Dict[str, Any]:
        """
        Main entry point for the manager agent.
        Handles both normal chat and agent task routing.
        """
        user_message = state["conversation_history"][-1]["content"] if state["conversation_history"] else ""
        current_agent_mode = state.get("agent_mode", False)
        
        # NEW: Check sidebar configuration
        has_company = bool(state.get("company_name"))
        has_jd = bool(state.get("job_description"))
        has_language = bool(state.get("target_language"))
        
        # If not in agent mode, handle as normal chat
        if not current_agent_mode:
            result = self.normal_chat(user_message, state)
            return {
                **result,
                "full_agent_trace": state.get("full_agent_trace", []) + [
                    {"agent": "manager", "mode": "normal_chat", "output": {"response": result.get("final_answer", "")}}
                ]
            }
        
        # NEW: Auto-route based on sidebar configuration
        # Priority: JD > Company > Language
        if has_jd and ("optimize" in user_message.lower() or "improve" in user_message.lower() or "match" in user_message.lower()):
            decision = {
                "thought": f"Sidebar has JD configured. Auto-routing to JD agent.",
                "next_agent": "jd_agent",
                "args": {"job_description": state.get("job_description")}
            }
        elif has_company and ("optimize" in user_message.lower() or "improve" in user_message.lower() or "tailor" in user_message.lower()):
            decision = {
                "thought": f"Sidebar has company '{state.get('company_name')}' configured. Auto-routing to company agent.",
                "next_agent": "company_agent",
                "args": {"company_name": state.get("company_name")}
            }
        elif has_language and ("translate" in user_message.lower() or "language" in user_message.lower()):
            decision = {
                "thought": f"Sidebar has language '{state.get('target_language')}' configured. Auto-routing to translation agent.",
                "next_agent": "translation_agent",
                "args": {"target_language": state.get("target_language")}
            }
        else:
            # No sidebar config or not applicable - analyze intent normally
            decision = self.analyze_intent(user_message, state)
        
        return {
            "manager_decision": decision,
            "agent_mode": True,
            "full_agent_trace": state.get("full_agent_trace", []) + [
                {"agent": "manager", "mode": "agent_mode", "output": decision}
            ]
        }

# Backwards compatible function interface
def manager_agent(state: AgentState) -> Dict[str, Any]:
    """
    Wrapper function to maintain compatibility with existing graph builder.
    """
    agent = ManagerAgent()
    return agent.run(state)
