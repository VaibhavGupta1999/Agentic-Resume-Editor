# System & Agent Architecture

## Table of Contents
1. [High-Level System Architecture](#high-level-system-architecture)
2. [Frontend-Backend Interaction](#frontend-backend-interaction)
3. [Agent Orchestration Flow](#agent-orchestration-flow)
4. [Tooling & APIs Used](#tooling--apis-used)
5. [Context Engineering & Reasoning](#context-engineering--reasoning)
6. [Design Decisions](#design-decisions)
7. [State Management](#state-management)

---

## High-Level System Architecture

### System Overview Diagram

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Streamlit UI]
        Upload[File Upload]
        Chat[Chat Interface]
        Preview[Resume Preview]
        Sidebar[Configuration Sidebar]
    end
    
    subgraph "API Layer"
        FastAPI[FastAPI Server]
        ChatEndpoint[/api/chat/]
        PDFEndpoint[/api/pdf/*]
    end
    
    subgraph "Orchestration Layer - LangGraph"
        Manager[Manager Agent]
        Router[Router Node]
        Company[Company Agent]
        JD[JD Matching Agent]
        Translation[Translation Agent]
        Section[Section Agent]
    end
    
    subgraph "External Services"
        Groq[Groq API - Qwen 32B]
        Tavily[Tavily API - Web Search]
        Firebase[Firebase - Storage]
    end
    
    subgraph "Processing Layer"
        PDFProc[PDF Processing]
        StateMan[State Management]
        VersionCtrl[Version Control]
    end
    
    UI --> Upload
    UI --> Chat
    UI --> Preview
    UI --> Sidebar
    
    Upload --> ChatEndpoint
    Chat --> ChatEndpoint
    Sidebar --> ChatEndpoint
    
    ChatEndpoint --> Manager
    PDFEndpoint --> PDFProc
    
    Manager --> Router
    Router --> Company
    Router --> JD
    Router --> Translation
    Router --> Section
    
    Company --> Groq
    JD --> Groq
    Translation --> Groq
    Section --> Groq
    
    Company -.-> Tavily
    Company -.-> Firebase
    JD -.-> Firebase
    
    Manager --> StateMan
    StateMan --> VersionCtrl
    
    Company --> FastAPI
    JD --> FastAPI
    Translation --> FastAPI
    Section --> FastAPI
    
    FastAPI --> UI
```

### Technology Stack

**Frontend:**
- **Streamlit** - Interactive web UI framework
- **HTML/CSS** - Custom styling via `unsafe_allow_html`
- **Session State** - Client-side state management

**Backend:**
- **FastAPI** - Modern async web framework
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation

**AI Orchestration:**
- **LangGraph** - Agent workflow orchestration
- **LangChain** - Agent framework and tools
- **Groq** - LLM inference (Qwen 32B model)

**Data Processing:**
- **pdfplumber** - PDF text extraction
- **fpdf** - PDF generation
- **Base64** - Encoding/decoding

**External APIs (Optional):**
- **Tavily** - Real-time web search
- **Firebase** - Persistent storage

---

## Frontend-Backend Interaction

### Request-Response Flow

```mermaid
sequenceDiagram
    participant User
    participant Streamlit
    participant FastAPI
    participant LangGraph
    participant Groq
    
    User->>Streamlit: Upload Resume
    Streamlit->>Streamlit: Save to Session State
    
    User->>Streamlit: Configure Sidebar (JD, Company, Language)
    Streamlit->>Streamlit: Store in Session
    
    User->>Streamlit: Send Chat Message
    Streamlit->>FastAPI: POST /api/chat/<br/>{message, history, resume, config}
    
    FastAPI->>LangGraph: Initialize State
    FastAPI->>LangGraph: Invoke Graph
    
    LangGraph->>Manager Agent: Process Request
    Manager Agent->>Router: Determine Next Agent
    
    alt JD Optimization
        Router->>JD Agent: Route to JD Agent
        JD Agent->>Groq: Analyze & Optimize
        Groq-->>JD Agent: Optimized Resume
    else Company Research
        Router->>Company Agent: Route to Company Agent
        Company Agent->>Groq: Optimize for Company
        Groq-->>Company Agent: Optimized Resume
    else Translation
        Router->>Translation Agent: Route to Translation
        Translation Agent->>Groq: Translate Resume
        Groq-->>Translation Agent: Translated Resume
    else Section Edit
        Router->>Section Agent: Route to Section Agent
        Section Agent->>Groq: Edit Section
        Groq-->>Section Agent: Modified Resume
    end
    
    LangGraph-->>FastAPI: Final State
    FastAPI-->>Streamlit: {response, resume, trace, agent_mode}
    
    Streamlit->>Streamlit: Update Session State
    Streamlit->>Streamlit: Update Preview
    Streamlit->>Streamlit: Show Agent Trace
    Streamlit-->>User: Display Results
```

### Data Flow

#### 1. **Upload Phase**
```
User → Streamlit File Uploader → Session State
                ↓
         (If PDF) → FastAPI /api/pdf/upload_resume
                ↓
           pdfplumber extraction
                ↓
         Return text → Update Session
```

#### 2. **Configuration Phase**
```
User Input (Sidebar) → Session State Variables
    ├── target_company
    ├── job_description
    └── target_language
```

#### 3. **Chat Phase**
```
User Message → Streamlit
        ↓
    Build Payload:
    {
        message: str,
        conversation_history: list,
        resume_text: str,
        agent_mode: bool,
        target_company: str | null,
        job_description: str | null,
        target_language: str | null
    }
        ↓
    POST to FastAPI /api/chat/
        ↓
    LangGraph Execution
        ↓
    Response:
    {
        response: str,
        current_resume: str,
        agent_trace: list,
        manager_decision: dict,
        agent_mode: bool
    }
        ↓
    Update Streamlit State
        ↓
    Rerender UI
```

---

## Agent Orchestration Flow

### LangGraph Workflow

```mermaid
graph LR
    Start([User Request]) --> Manager[Manager Agent]
    
    Manager --> |Analyze Intent| Router{Router Node}
    
    Router --> |"Company Mentioned"| CompanyAgent[Company Agent]
    Router --> |"JD Provided"| JDAgent[JD Agent]
    Router --> |"Language Specified"| TransAgent[Translation Agent]
    Router --> |"Section Edit Request"| SectionAgent[Section Agent]
    Router --> |"Normal Chat"| Final[Final Response]
    
    CompanyAgent --> |Optimized Resume| Final
    JDAgent --> |Matched Resume| Final
    TransAgent --> |Translated Resume| Final
    SectionAgent --> |Modified Resume| Final
    
    Final --> End([Return to User])
    
    style Manager fill:#4CAF50
    style Router fill:#FF9800
    style CompanyAgent fill:#2196F3
    style JDAgent fill:#9C27B0
    style TransAgent fill:#00BCD4
    style SectionAgent fill:#E91E63
    style Final fill:#607D8B
```

### Agent Responsibilities

#### **Manager Agent** 🎯
**Role:** Central coordinator and mode controller

**Responsibilities:**
1. **Mode Detection**: Determines if user wants to switch between Normal/Agent mode
2. **Intent Analysis**: Understands what the user wants to accomplish
3. **Routing Decision**: Decides which specialist agent to invoke
4. **Priority System**: 
   - Job Description (highest)
   - Target Company
   - Target Language
   - Explicit user request
5. **Direct Response**: Handles general questions in Normal mode

**Decision Logic:**
```python
if "agent mode" in message:
    switch_to_agent_mode()
elif agent_mode:
    if job_description:
        route_to("jd_agent")
    elif target_company:
        route_to("company_agent")
    elif target_language:
        route_to("translation_agent")
    elif section_edit_keywords:
        route_to("section_agent")
else:
    provide_normal_chat_response()
```

---

#### **Router Node** 🔀
**Role:** Conditional edge handler

**Responsibilities:**
1. Reads `manager_decision` from state
2. Returns next agent name as string
3. Maps to graph edges

**Logic:**
```python
def router_node(state):
    decision = state.get("manager_decision", {})
    next_agent = decision.get("next_agent", "final_response")
    return next_agent
```

---

#### **Company Agent** 🏢
**Role:** Company-specific optimization

**Process:**
1. Extract company name from state
2. (Optional) Use Tavily API for real-time research
3. Build context with company culture, values, tech stack
4. Optimize resume to align with company
5. Return optimized resume

**Tool Used:** `company_tool.py`

---

#### **JD Matching Agent** 📋
**Role:** Job description analysis and optimization

**Process:**
1. **Extract JD Requirements**:
   - Technical skills
   - Soft skills
   - Responsibilities
   - Must-haves vs Nice-to-haves

2. **Calculate Initial Score**:
   - Count skill overlaps
   - Score = (matched_skills / total_jd_skills) * 100

3. **Apply 7 Optimization Strategies**:
   1. Stronger action verbs
   2. Natural keyword integration
   3. Quantified achievements
   4. Content reordering
   5. Tailored summary
   6. JD terminology adoption
   7. Transferable skills emphasis

4. **Calculate Final Score**:
   - Re-score optimized resume
   - Show improvement percentage

5. **Generate Recommendations**:
   - List missing skills
   - Suggest additions

**Tool Used:** `jd_tool.py`

---

#### **Translation Agent** 🌍
**Role:** Professional resume translation

**Process:**
1. Extract target language from state
2. Send entire resume to Groq with translation prompt
3. Preserve formatting and structure
4. Return translated resume

**Tool Used:** `translation_tool.py`

---

#### **Section Agent** ✍️
**Role:** Targeted resume edits

**Process:**
1. Identify section to modify (experience, skills, education, summary)
2. Extract specific change request
3. Apply focused modification
4. Maintain consistency
5. Return updated resume

**Tool Used:** `section_tool.py`

---

## Tooling & APIs Used

### Core Technologies

| Tool | Purpose | Version | Usage |
|------|---------|---------|-------|
| **FastAPI** | Backend HTTP server | Latest | REST API endpoints |
| **Streamlit** | Frontend UI | Latest | Interactive web interface |
| **LangGraph** | Agent orchestration | Latest | Multi-agent workflow management |
| **LangChain** | Agent framework | Latest | Tool integration, prompts |
| **Groq** | LLM inference | Qwen 32B | All AI reasoning and generation |

### Supporting Libraries

| Library | Purpose | Usage |
|---------|---------|-------|
| **Pydantic** | Data validation | Request/response models |
| **pdfplumber** | PDF extraction | Resume and JD upload processing |
| **fpdf** | PDF generation | Resume download as PDF |
| **python-dotenv** | Environment config | API key management |

### External APIs

#### **Groq API** (Required)
- **Model**: `qwen2.5-32b-instruct`
- **Purpose**: All AI reasoning, optimization, translation
- **Rate Limits**: Free tier - 30 requests/minute
- **Latency**: ~1-2 seconds per request
- **Cost**: Free

#### **Tavily API** (Optional)
- **Purpose**: Real-time company research
- **Endpoint**: `tavily.search()`
- **Usage**: Company agent tool
- **Fallback**: Generic placeholder if not configured

#### **Firebase** (Optional)
- **Services Used**: Firestore
- **Collections**:
  - `conversations/{user_id}/{conversation_id}`
  - `resume_versions/{user_id}/{resume_id}`
- **Purpose**: Persistent storage across sessions
- **Fallback**: In-memory only if not configured

---

## Context Engineering & Reasoning

### Prompt Engineering Strategy

#### 1. **System Prompts**
Each agent has a carefully crafted system prompt:

**Example - JD Agent System Prompt:**
```
You are a resume optimization specialist expert at analyzing job descriptions.

Your task:
1. Extract all technical and soft skills from the JD
2. Calculate initial match score
3. Optimize resume using 7 strategies
4. Calculate final match score
5. Provide recommendations

Be specific, quantify improvements, and maintain professional tone.
```

**Key Principles:**
- ✅ Clear role definition
- ✅ Explicit task breakdown
- ✅ Expected output format
- ✅ Tone and style guidance

---

#### 2. **Context Window Management**

**Challenge**: Resume + JD + conversation history can exceed context limits

**Solution:**
- Prioritize recent conversation (last 5 messages)
- Truncate old history
- Keep resume and JD intact
- Use structured state to minimize redundancy

**State Size Optimization:**
```python
# Only pass essential fields to LLM
context = {
    "resume": state["current_resume_text"],  # ~1-2K tokens
    "jd": state["job_description"],           # ~500-1K tokens
    "last_5_messages": state["conversation_history"][-5:],  # ~500 tokens
    "user_request": state["conversation_history"][-1]  # ~50 tokens
}
# Total: ~2-4K tokens (well under 32K limit)
```

---

#### 3. **Few-Shot Examples**

For complex tasks (JD matching), we use few-shot prompting:

```
Example 1:
JD Skills: Python, AWS, Docker
Resume Skills: Python, React, Git
Match Score: 33% (1/3 matched)

After Optimization:
Resume Skills: Python, AWS, Docker, React, Git
Match Score: 100% (3/3 matched)

Now analyze this JD...
```

---

#### 4. **Chain of Thought Reasoning**

Agents are instructed to think step-by-step:

```
Manager Agent Reasoning:
1. User said "optimize my resume"
2. I see job_description is set in config
3. This is an optimization request
4. JD takes priority over company
5. Decision: Route to jd_agent
```

This is captured in `manager_decision` and shown in Agent Trace.

---

#### 5. **Structured Output**

We enforce JSON output for consistency:

```python
# Tool response format
{
    "optimized_resume": "...",
    "changes": ["Added Docker", "Quantified impact"],
    "before_score": 33,
    "after_score": 78,
    "recommendations": ["Consider adding AWS certification"]
}
```

Benefits:
- ✅ Easy parsing
- ✅ Predictable structure
- ✅ Better error handling
- ✅ Clear agent trace

---

## Design Decisions

### 1. **Why LangGraph over LangChain Agents?**

**Reason:**
- ✅ **Explicit control flow** - We define exact edges between agents
- ✅ **State management** - Centralized state accessible to all nodes
- ✅ **Debugging** - Easy to trace execution path
- ✅ **Scalability** - Can add more agents without refactoring

**Trade-off:** More boilerplate code, but better control

---

### 2. **Why Dual Mode (Normal + Agent Mode)?**

**Reason:**
- ✅ **Better UX** - Users can ask questions before committing to edits
- ✅ **Cost savings** - Normal mode uses simpler prompts
- ✅ **Safety** - Prevents accidental resume modifications
- ✅ **Flexibility** - Users control when AI edits their resume

**Implementation:**
```python
if agent_mode:
    # Use full agent graph
    result = graph.invoke(state)
else:
    # Simple chat response from manager
    result = manager_agent_chat(state)
```

---

### 3. **Why Sidebar Auto-Routing?**

**Reason:**
- ✅ **User convenience** - Set once, use in multiple requests
- ✅ **Context preservation** - JD/company stays active across chat
- ✅ **Smart defaults** - System knows what user wants
- ✅ **Priority system** - Clear precedence (JD > Company > Language)

**Trade-off:** Slightly more complex routing logic

---

### 4. **Why Version Control in Frontend?**

**Reason:**
- ✅ **User confidence** - Easy to undo mistakes
- ✅ **Exploration** - Try different optimizations
- ✅ **Comparison** - See before/after
- ✅ **Recovery** - Revert to any previous version

**Implementation:**
```python
# Streamlit session state
version_stack = [v1, v2, v3, v4]  # All versions
current_version_index = 3          # Currently viewing v4

# Undo: current_version_index -= 1
# Redo: current_version_index += 1
```

---

### 5. **Why FastAPI over Flask?**

**Reason:**
- ✅ **Async support** - Better for LLM API calls
- ✅ **Type safety** - Pydantic validation
- ✅ **Auto docs** - Built-in Swagger UI
- ✅ **Performance** - ASGI server (Uvicorn)
- ✅ **Modern** - Python 3.10+ features

---

### 6. **Why Streamlit over React?**

**Reason:**
- ✅ **Rapid development** - Python-only, no JS needed
- ✅ **Built-in components** - Chat, file upload, text areas
- ✅ **Session state** - Easy state management
- ✅ **Prototyping** - Perfect for MVP and demos

**Trade-off:** Less customization than React, but faster to build

---

### 7. **Why Optional APIs (Tavily, Firebase)?**

**Reason:**
- ✅ **Graceful degradation** - Core functionality works offline
- ✅ **Cost control** - Free tier users don't need paid APIs
- ✅ **Development** - Easier local testing without services
- ✅ **Flexibility** - Users choose enhanced features

**Implementation:**
```python
try:
    from .utils.firebase_manager import FirebaseManager
    firebase = FirebaseManager()
    firebase.save_conversation(...)
except Exception:
    print("Firebase not configured, continuing without it")
```

---

## State Management

### AgentState Schema

```python
class AgentState(TypedDict):
    # Core Data
    resume_text: str                    # Original uploaded resume
    current_resume_text: str            # Latest version (editable)
    parsed_resume: Dict[str, Any]       # Structured resume data
    
    # Configuration
    job_description: Optional[str]      # From sidebar or user
    company_name: Optional[str]         # From sidebar or user
    target_language: Optional[str]      # From sidebar or user
    
    # Conversation
    conversation_history: List[Dict]    # All messages
    
    # Workflow Control
    agent_mode: bool                    # Normal or Agent mode
    manager_decision: Optional[Dict]    # Manager's routing decision
    last_agent_used: Optional[str]      # Last specialist agent
    
    # Results
    final_answer: Optional[str]         # Response to user
    changes: List[str]                  # List of modifications
    agent_outputs: Dict[str, Any]       # Individual agent results
    
    # Metadata
    full_agent_trace: List[Dict]        # Complete execution log
    version_history: List[str]          # Past resume versions
    current_version_id: Optional[str]   # Current version ID
    resume_json: Optional[Dict]         # Parsed PDF structure
```

### State Flow Through Graph

```
Initial State (from FastAPI)
        ↓
Manager Agent (modifies: manager_decision, agent_mode)
        ↓
Router Node (reads: manager_decision)
        ↓
Specialist Agent (modifies: current_resume_text, changes, agent_outputs)
        ↓
Final Response (modifies: final_answer, full_agent_trace)
        ↓
Return to FastAPI
        ↓
Return to Streamlit
        ↓
Update Session State
```

---

## Performance Considerations

### 1. **Latency**
- Average request: 2-4 seconds
- Breakdown:
  - Network to Groq: 100-200ms
  - LLM inference: 1-2s
  - Processing: 100-300ms
  - Network to client: 100-200ms

### 2. **Optimization Strategies**
- ✅ Use streaming for long responses (future enhancement)
- ✅ Cache frequently used company data
- ✅ Minimize state size
- ✅ Async FastAPI endpoints

### 3. **Error Handling**
- ✅ Graceful API failures
- ✅ Retry logic for transient errors
- ✅ Clear error messages to user
- ✅ State preservation on failure

---

## Security Considerations

### 1. **API Key Management**
- ✅ Environment variables only
- ✅ Never commit `.env` to git
- ✅ `.gitignore` protects secrets

### 2. **Input Validation**
- ✅ Pydantic models validate all inputs
- ✅ File upload restrictions (PDF, TXT, MD only)
- ✅ Size limits on uploads

### 3. **Data Privacy**
- ✅ No external logging of resume content
- ✅ Firebase data isolated per user
- ✅ No analytics or tracking

---

## Future Enhancements

### Planned Improvements

1. **Streaming Responses**
   - Real-time token streaming
   - Better perceived latency

2. **Multi-User Support**
   - Authentication system
   - User-specific storage

3. **Advanced Resume Parsing**
   - Extract structured sections
   - Preserve formatting in optimization

4. **Collaborative Features**
   - Share resume versions
   - Team feedback

5. **A/B Testing**
   - Compare different optimization strategies
   - Track success metrics

---

## Conclusion

This architecture prioritizes:
- ✅ **Modularity** - Each agent is independent
- ✅ **Scalability** - Easy to add new agents
- ✅ **Reliability** - Graceful degradation
- ✅ **User Experience** - Fast, intuitive, informative
- ✅ **Maintainability** - Clear separation of concerns

The system demonstrates professional software engineering practices suitable for production deployment while maintaining simplicity and clarity in design.

---

**Author:** Vaibhav Gupta  
**Last Updated:** December 2024
