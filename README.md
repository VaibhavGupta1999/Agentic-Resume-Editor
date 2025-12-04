# Resume Editor AI 📝

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Latest-FF4B4B.svg)](https://streamlit.io/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Latest-6B46C1.svg)](https://langchain.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **A production-ready Conversational Resume Optimization System** built with LangGraph, FastAPI, and Streamlit.

**Powered by Groq & Qwen 32B** | **4 Intelligent Agents** | **Real-time Resume Optimization**

---

## 🌟 Overview

Resume Editor AI is an intelligent multi-agent system that helps users optimize their resumes through natural conversation. Upload your resume, chat with AI agents, and watch as specialist agents analyze and improve your resume for specific companies, job descriptions, or target audiences.

### ✨ Key Features

- 🤖 **4 Specialist Agents** - Company research, JD matching, translation, section enhancement
- 📊 **Before/After Scoring** - See exact match improvement (33% → 78%)
- 📄 **JD PDF Upload** - Upload job descriptions as PDF with auto-extraction
- 🎯 **Smart Sidebar Config** - Set company, JD, language for auto-routing
- ⏪ **Version Control** - Undo/redo with full history tracking
- 💬 **Dual Chat Modes** - Normal chat + Agent mode
- 📥 **Download Options** - Export as TXT or PDF
- 👁️ **Agent Trace** - See agent reasoning and decision-making

---

## 🎥 Demo

![Resume Editor Demo](https://via.placeholder.com/800x450.png?text=Resume+Editor+AI+Demo)

---

## 🏗️ Architecture

### Tech Stack

**Backend:**
- **Framework**: FastAPI (Python 3.10+)
- **Orchestration**: LangGraph
- **LLM**: Groq (Qwen 32B)
- **PDF Processing**: pdfplumber, fpdf
- **Agents**: Manager (dual modes), Company, JD, Translation, Section

**Frontend:**
- **Framework**: Streamlit
- **Features**: Chat UI, Live Resume Preview, Agent Trace, Version Control

**Optional Services:**
- **Tavily API**: Real-time company research
- **Firebase**: Persistent conversation history

### System Architecture

```
┌─────────────────┐
│   Streamlit UI  │  (Frontend)
└────────┬────────┘
         │
         │ HTTP/REST
         │
┌────────▼────────┐
│   FastAPI       │  (Backend)
│   + LangGraph   │
└────────┬────────┘
         │
    ┌────┴─────┐
    │          │
┌───▼──┐   ┌──▼───┐
│ Groq │   │Tavily│  (External APIs)
│ LLM  │   │ API  │
└──────┘   └──────┘
```

---

## 🤖 The 4 Intelligent Agents

### 1. **Company Research & Optimization Agent** 🏢

Optimizes resumes for specific target companies.

**Capabilities:**
- Uses Tavily API for real-time company research (optional)
- Analyzes company culture, values, and tech stack
- Adjusts resume tone and keywords to match company hiring patterns
- Emphasizes relevant experience

**Usage:** `"optimize for Google"` or set Target Company in sidebar

---

### 2. **Job Description Matching Agent** 📋 ⭐ ENHANCED

Analyzes job descriptions and intelligently optimizes resumes.

**Capabilities:**
- **Deep JD Analysis**: Extracts technical skills, soft skills, responsibilities, must-haves, nice-to-haves
- **Before/After Scoring**: Shows match improvement (e.g., 33% → 78% +45%)
- **Gap Analysis**: Identifies matched vs missing skills
- **Intelligent Optimization** with 7 strategies:
  1. Highlights relevant experience with stronger action verbs
  2. Adds keywords naturally where they fit
  3. Quantifies achievements with metrics
  4. Reorders content for relevance
  5. Tailors summary to match JD requirements
  6. Uses JD language and terminology
  7. Emphasizes transferable skills

**Usage:** Upload JD PDF in sidebar, then `"optimize my resume"`

**Example Output:**
```
✅ Match Score: 33% → 78% (+45% improvement)

Your resume match improved from 33% to 78%. 
Still consider adding: Docker, Kubernetes, AWS

Matched Skills: Python, React, SQL, Git
Missing Skills: Docker, Kubernetes

Optimized resume is on the right!
```

---

### 3. **Translation & Localization Agent** 🌍

Translates resumes while maintaining professional quality.

**Capabilities:**
- Translates entire resume to target language
- Preserves professional tone and formatting
- Maintains structure and readability

**Usage:** `"translate to Spanish"` or set Target Language in sidebar

---

### 4. **Section Enhancement Agent** ✍️

Improves specific resume sections or makes precise edits.

**Capabilities:**
- Makes specific changes (e.g., "change GPA to 9")
- Enhances sections (e.g., "improve experience section")
- Adds quantification, action verbs, impact statements
- Maintains consistency across document

**Usage:** `"improve my skills section"` or `"change my GPA to 9"`

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Groq API Key - [Get it free here](https://console.groq.com)

### Installation

#### 1️⃣ Clone the Repository

```bash
git clone https://github.com/yourusername/resume-editor-ai.git
cd resume-editor-ai
```

#### 2️⃣ Install Dependencies

```bash
pip install -r backend/requirements.txt
```

**What this installs:**
- FastAPI & Uvicorn (backend server)
- LangGraph & LangChain (agent orchestration)
- Groq (AI model)
- Streamlit (frontend UI)
- pdfplumber & fpdf (PDF processing)
- All other dependencies

#### 3️⃣ Configure Environment Variables

Create or update the `.env` file in the project root:

```env
# Required
GROQ_API_KEY=your_groq_api_key_here

# Optional - Enhanced Features
TAVILY_API_KEY=your_tavily_key_here
FIREBASE_CREDENTIALS_PATH=path/to/firebase.json
```

**Get your API keys:**
- **Groq API Key**: [https://console.groq.com](https://console.groq.com)
- **Tavily API Key** (optional): [https://tavily.com](https://tavily.com)

#### 4️⃣ Run the Application

You need **TWO terminal windows** running simultaneously:

**Terminal 1 - Backend Server:**
```bash
uvicorn backend.main:app --reload
```

**Expected output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process using WatchFiles
INFO:     Application startup complete.
```

**Terminal 2 - Frontend (Streamlit):**
```bash
streamlit run frontend/app.py
```

**Expected output:**
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

Your browser will automatically open to `http://localhost:8501`

**⚠️ IMPORTANT:** Keep both terminals running while using the app!

### Stopping the Application

1. In Terminal 1 (backend): Press `Ctrl + C`
2. In Terminal 2 (frontend): Press `Ctrl + C`

---

## 📖 Usage Guide

### Step-by-Step Tutorial

#### 1. Upload Your Resume

- Click **"Browse files"** button
- Select a `.pdf`, `.txt`, or `.md` file containing your resume
- Click **"Open"**
- You'll see "Resume uploaded successfully!"

#### 2. Configure Sidebar (Optional but Recommended)

Use the **sidebar** to set your preferences:
- **Target Company**: Enter company name (e.g., "Google", "Microsoft")
- **Job Description**: Paste JD text OR upload JD PDF
- **Target Language**: Enter language (e.g., "Spanish", "French")

💡 **TIP**: Upload JD as PDF for automatic text extraction!

#### 3. Start Chatting (Normal Mode)

The system starts in **Normal Chat Mode**. Try these:

```
User: "How can you help me?"
Bot: "I can help you optimize your resume! Say 'Go to Agent Mode' to get started."

User: "What can you do?"
Bot: [Explains capabilities naturally]
```

#### 4. Switch to Agent Mode

```
User: "Go to agent mode"
Bot: "Switching to Agent Mode! Now I can help you optimize your resume..."
```

OR say any of these to auto-switch:
- "Edit my resume"
- "I want to optimize my resume"
- "Help me improve this"

#### 5. Use the Specialist Agents

Once in Agent Mode, the manager will automatically route to the appropriate agent:

**Company Optimization:**
```
User: "Optimize this for Google"
→ Routes to Company Agent (uses sidebar company if set)
```

**Job Description Matching:**
```
User: "Match with this job description"
→ Routes to JD Agent (uses sidebar JD if uploaded)
→ Shows: "Match Score: 33% → 78% (+45% improvement)"
```

**Translation:**
```
User: "Translate to Spanish"
→ Routes to Translation Agent (uses sidebar language if set)
```

**Section Enhancement:**
```
User: "Improve my skills section"
OR "Change my GPA to 9"
→ Routes to Section Agent
```

#### 6. Additional Features

**Version Control:**
- **⏪ Undo**: Revert to previous version
- **⏩ Redo**: Restore next version
- **📜 Version History**: View current version number

**Download:**
- **📄 Download as TXT**: Instant plain text download
- **📥 Download as PDF**: Generate formatted PDF (handles special characters automatically)

**Agent Trace:**
- Expand **"Agent Trace & Reasoning"** to see:
  - Which agent processed your request
  - The agent's decision-making process
  - Match scores, skills analysis, and more

---

## 💡 Smart Features Explained

### Sidebar Configuration (Auto-Routing)

When you set configuration in the sidebar, the Manager Agent automatically uses it:

**Priority System:**
1. **Job Description** (highest priority)
2. **Target Company**
3. **Target Language**

**Example:**
```
Sidebar: Target Company = "Google", Job Description = [uploaded PDF]
User: "optimize my resume"
→ Manager routes to JD Agent (JD has higher priority)
→ Uses the uploaded JD for optimization
```

### JD Agent Intelligence

The enhanced JD Agent provides deep analysis:

1. **Extracts Requirements**: Technical skills, soft skills, experience, responsibilities
2. **Calculates Initial Score**: Based on skill overlap
3. **Optimizes Strategically**: 7 different optimization techniques
4. **Calculates Final Score**: Shows improvement
5. **Provides Recommendations**: Suggests additional skills to add

---

## 📂 Project Structure

```
careerflow-resume-ai/
├── backend/
│   ├── api/
│   │   ├── chat.py              # Main chat endpoint
│   │   ├── pdf_operations.py    # PDF handling
│   │   └── router.py            # API router
│   ├── graph/
│   │   ├── agents/              # 4 specialist agents
│   │   │   ├── manager_agent.py
│   │   │   ├── company_agent.py
│   │   │   ├── jd_agent.py
│   │   │   ├── translation_agent.py
│   │   │   └── section_agent.py
│   │   ├── tools/               # Agent tools
│   │   ├── state.py             # Graph state management
│   │   └── graph_builder.py     # LangGraph orchestration
│   ├── utils/
│   │   ├── llm_client.py        # Groq client
│   │   └── firebase_client.py   # Firebase integration
│   ├── main.py                  # FastAPI app
│   └── requirements.txt         # Python dependencies
├── frontend/
│   └── app.py                   # Streamlit UI
├── .env                         # Environment variables
├── .gitignore
└── README.md
```

---

## 📋 API Endpoints

### Chat
- `POST /api/chat/` - Main chat endpoint (supports both modes, accepts sidebar config)

### PDF Operations
- `POST /api/pdf/upload_resume` - Upload PDF resume
- `POST /api/pdf/edit_resume` - Edit resume sections
- `GET /api/pdf/download_resume/{resume_id}` - Download as PDF

### Legacy
- `POST /api/upload/` - Upload other file types
- `GET /api/versions/` - Version history

---

## 🔧 Configuration

### Environment Variables

#### Required
```env
GROQ_API_KEY=your_groq_api_key_here
```
Get your key from: [https://console.groq.com](https://console.groq.com)

#### Optional (Enhanced Features)

**TAVILY_API_KEY** - Real-time company research
```env
TAVILY_API_KEY=your_tavily_key_here
```
- Get from: [https://tavily.com](https://tavily.com)
- **With it**: Real company culture, values, tech stack, recent news
- **Without it**: Generic placeholder data (still works!)

**FIREBASE_CREDENTIALS_PATH** - Persistent storage
```env
FIREBASE_CREDENTIALS_PATH=path/to/firebase.json
```
- **With it**: Persistent conversation history across sessions
- **Without it**: In-memory storage only (data lost on restart)

---

## 🐛 Troubleshooting

### Backend Won't Start
- Check if port 8000 is available
- Verify all dependencies installed: `pip install -r backend/requirements.txt`
- Check Groq API key in `.env`

### Frontend Won't Start
- Check if port 8501 is available
- Verify Streamlit is installed
- Ensure backend is running first

### Resume Not Updating
- Refresh the page
- Check Agent Trace for errors
- Verify backend connection

### PDF Download Fails
- Try TXT download first
- Check browser console for errors
- Ensure resume text isn't empty

### Section Agent Not Working
- Make sure you're in agent mode ("go to agent mode")
- Use keywords: "change", "modify", "update", "improve", "edit"
- Specify section: "summary", "experience", "education", "skills"

---

## 🎯 Example Usage Sessions

### Session 1: JD-Based Optimization
```
1. Upload resume.pdf
2. Sidebar → Upload job_description.pdf
3. "go to agent mode"
4. "optimize my resume"
5. Result: Match 33% → 78%, resume optimized
6. Download optimized resume as PDF
```

### Session 2: Company-Specific Tailoring
```
1. Upload resume.txt
2. Sidebar → Target Company: "Google"
3. "go to agent mode"
4. "optimize for google"
5. Result: Resume tailored for Google culture
```

### Session 3: Multi-Language Resume
```
1. Upload resume.md
2. Sidebar → Target Language: "Spanish"
3. "go to agent mode"
4. "translate my resume"
5. Result: Professional Spanish translation
6. Undo if needed, download both versions
```

---

## 📊 Testing Checklist

- [x] Upload PDF resume
- [x] Upload TXT/MD resume
- [x] Upload JD as PDF
- [x] Set target company in sidebar
- [x] Company Agent optimization
- [x] JD Agent with match scoring
- [x] Translation Agent
- [x] Section Agent (specific edits)
- [x] Undo/Redo functionality
- [x] Download as TXT
- [x] Download as PDF
- [x] Agent Trace visibility
- [x] Normal chat mode
- [x] Agent mode switching

## 🚀 Deployment

### Recommended Platforms

**Backend:**
- Railway
- Render
- Heroku
- Google Cloud Run

**Frontend:**
- Streamlit Cloud
- Vercel
- Heroku

**Database:**
- Firebase (already integrated)

### Environment Variables for Production

```env
GROQ_API_KEY=<your_key>
TAVILY_API_KEY=<optional>
FIREBASE_CREDENTIALS_PATH=<optional>
```

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---
## 🙏 Acknowledgments

Built with:
- **[LangGraph](https://langchain.com/)** - Agent orchestration
- **[Groq](https://groq.com/)** - LLM inference
- **[FastAPI](https://fastapi.tiangolo.com/)** - Backend framework
- **[Streamlit](https://streamlit.io/)** - Frontend UI
- **[Tavily](https://tavily.com/)** - Web search (optional)
- **[Firebase](https://firebase.google.com/)** - Storage (optional)

---
## 👨‍💻 Author

**Vaibhav Gupta**

---

## ⭐ Support

If you found this project helpful, please give it a star ⭐ on GitHub!

---

**🎉 Ready to optimize your resume? Start the app and try it!**
# Agentic-Resume-Editor
