import streamlit as st
import requests
import json
import os

# Backend URL
BACKEND_URL = "http://localhost:8000"

st.set_page_config(page_title="Resume Editor", layout="wide")

st.title("Resume Editor")
st.markdown("### Powered by Groq & Qwen 32B")

# Sidebar for configuration
with st.sidebar:
    st.header("Configuration")
    target_company = st.text_input("Target Company", placeholder="e.g. Google, Microsoft")
    job_description = st.text_area("Job Description", placeholder="Paste JD here...", height=100)
    
    # JD PDF Upload
    st.caption("Or upload JD as PDF:")
    jd_file = st.file_uploader("Upload Job Description PDF", type=["pdf"], key="jd_uploader")
    if jd_file:
        with st.spinner("Extracting JD from PDF..."):
            try:
                import pdfplumber
                import io
                
                # Read PDF and extract text
                pdf_bytes = io.BytesIO(jd_file.read())
                jd_text = ""
                with pdfplumber.open(pdf_bytes) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            jd_text += page_text + "\n"
                
                # Store in session state
                st.session_state["extracted_jd"] = jd_text.strip()
                st.success(f"Extracted {len(jd_text)} characters from JD PDF!")
                
                # Update the text area with extracted text
                job_description = jd_text.strip()
            except Exception as e:
                st.error(f"Error extracting JD: {e}")
    
    target_language = st.text_input("Target Language", placeholder="e.g. French, Spanish")
    
    st.divider()
    st.info("Upload your resume to get started.")

# Session state initialization
if "messages" not in st.session_state:
    st.session_state.messages = []
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "current_resume" not in st.session_state:
    st.session_state.current_resume = ""
if "agent_trace" not in st.session_state:
    st.session_state.agent_trace = []
if "agent_mode" not in st.session_state:
    st.session_state.agent_mode = False
# Version history for undo/redo
if "version_stack" not in st.session_state:
    st.session_state.version_stack = []
if "current_version_index" not in st.session_state:
    st.session_state.current_version_index = -1
# Sidebar configuration states
if "extracted_jd" not in st.session_state:
    st.session_state.extracted_jd = ""

# File Uploader
uploaded_file = st.file_uploader("Upload Resume (PDF, Text, or Markdown)", type=["pdf", "txt", "md"])
if uploaded_file:
    file_type = uploaded_file.name.split('.')[-1].lower()
    
    if file_type == 'pdf':
        # Upload PDF to backend for processing
        with st.spinner("Processing PDF..."):
            try:
                files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
                response = requests.post(f"{BACKEND_URL}/api/pdf/upload_resume", files=files)
                
                if response.status_code == 200:
                    data = response.json()
                    resume_json = data.get("resume_json", {})
                    content = resume_json.get("raw_text", "")
                    
                    if content != st.session_state.resume_text:
                        st.session_state.resume_text = content
                        st.session_state.current_resume = content
                        # Sync text area key
                        st.session_state["resume_preview"] = content
                        
                        # Add to version stack
                        st.session_state.version_stack.append(content)
                        st.session_state.current_version_index = len(st.session_state.version_stack) - 1
                        st.success("PDF resume uploaded and processed successfully!")
                else:
                    st.error(f"Error processing PDF: {response.text}")
            except Exception as e:
                st.error(f"Error uploading PDF: {e}")
    else:
        # Handle text/markdown files
        content = uploaded_file.read().decode("utf-8")
        if content != st.session_state.resume_text:
            st.session_state.resume_text = content
            st.session_state.current_resume = content
            st.session_state["resume_preview"] = content
            
            # Add to version stack
            st.session_state.version_stack.append(content)
            st.session_state.current_version_index = len(st.session_state.version_stack) - 1
            
            st.success("Resume uploaded successfully!")

# Main Chat Interface
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Chat with Manager Agent")
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("How can I help you with your resume?"):
        # Add user message to state
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
            
        # Prepare payload
        # Use extracted JD if available, otherwise use typed JD
        final_jd = st.session_state.get("extracted_jd", "") or job_description
        
        payload = {
            "message": prompt,
            "conversation_history": st.session_state.messages[:-1],
            "resume_text": st.session_state.current_resume,
            "agent_mode": st.session_state.agent_mode,  # Send current agent mode
            # NEW: Sidebar configuration
            "target_company": target_company if target_company else None,
            "job_description": final_jd if final_jd else None,
            "target_language": target_language if target_language else None
        }
        
        # Call Backend
        with st.spinner("Manager Agent is thinking..."):
            try:
                response = requests.post(f"{BACKEND_URL}/api/chat/", json=payload)
                if response.status_code == 200:
                    data = response.json()
                    
                    bot_response = data.get("response", "No response.")
                    manager_decision = data.get("manager_decision", {})
                    new_trace = data.get("agent_trace", [])
                    current_resume = data.get("current_resume", "")
                    new_agent_mode = data.get("agent_mode", False)
                    
                    # Update state
                    st.session_state.messages.append({"role": "assistant", "content": bot_response})
                    
                    # Save version if resume changed
                    if current_resume and current_resume != st.session_state.current_resume:
                        # Add to version stack
                        st.session_state.version_stack.append(current_resume)
                        st.session_state.current_version_index = len(st.session_state.version_stack) - 1
                    
                    st.session_state.current_resume = current_resume
                    st.session_state["resume_preview"] = current_resume
                    st.session_state.agent_trace = new_trace
                    st.session_state.agent_mode = new_agent_mode  # Persist agent mode
                    
                    with st.chat_message("assistant"):
                        st.markdown(bot_response)
                        
                    # Force rerun to update other columns
                    st.rerun()
                else:
                    error_msg = f"Error {response.status_code}: {response.text}"
                    st.session_state.messages.append({"role": "assistant", "content": f"❌ {error_msg}"})
                    st.error(error_msg)
                    st.rerun()
            except Exception as e:
                error_msg = f"Connection Error: {e}"
                st.session_state.messages.append({"role": "assistant", "content": f"❌ {error_msg}"})
                st.error(error_msg)
                st.rerun()

with col2:
    st.subheader("Live Resume Preview")
    
    # Undo/Redo buttons
    col_undo, col_redo, col_versions = st.columns([1, 1, 2])
    with col_undo:
        if st.button("⏪ Undo") and st.session_state.current_version_index > 0:
            st.session_state.current_version_index -= 1
            st.session_state.current_resume = st.session_state.version_stack[st.session_state.current_version_index]
            st.session_state["resume_preview"] = st.session_state.current_resume
            st.success("Reverted to previous version!")
            st.rerun()
    
    with col_redo:
        if st.button("⏩ Redo") and st.session_state.current_version_index < len(st.session_state.version_stack) - 1:
            st.session_state.current_version_index += 1
            st.session_state.current_resume = st.session_state.version_stack[st.session_state.current_version_index]
            st.session_state["resume_preview"] = st.session_state.current_resume
            st.success("Restored next version!")
            st.rerun()
    
    with col_versions:
        if st.button("📜 Version History"):
            st.info(f"Version {st.session_state.current_version_index + 1} of {len(st.session_state.version_stack)}")
    
    st.text_area("Current Resume", value=st.session_state.current_resume, height=500, key="resume_preview")
    
    # Download button
    if st.session_state.current_resume:
        col_download1, col_download2 = st.columns([1, 1])
        with col_download1:
            # Download as Text
            st.download_button(
                label="📄 Download as TXT",
                data=st.session_state.current_resume,
                file_name="resume.txt",
                mime="text/plain"
            )
        with col_download2:
            # Download as PDF
            if st.button("📥 Download as PDF"):
                with st.spinner("Generating PDF..."):
                    try:
                        # Send resume text to backend for PDF conversion
                        import io
                        from fpdf import FPDF
                        
                        pdf = FPDF()
                        pdf.add_page()
                        pdf.set_font("Arial", size=11)
                        
                        # Split text and add to PDF
                        for line in st.session_state.current_resume.split('\n'):
                            # Sanitize line to remove incompatible characters
                            safe_line = line.encode('latin-1', 'replace').decode('latin-1')
                            pdf.multi_cell(0, 5, safe_line)
                        
                        # Save to bytes
                        # Fix encoding issues by replacing incompatible characters
                        pdf_content = pdf.output(dest='S').encode('latin-1', 'replace')
                        
                        st.download_button(
                            label="💾 Save PDF",
                            data=pdf_content,
                            file_name="resume.pdf",
                            mime="application/pdf"
                        )
                        st.success("PDF ready!")
                    except Exception as e:
                        st.error(f"Error generating PDF: {e}")
    
    with st.expander("Agent Trace & Reasoning", expanded=True):
        if st.session_state.agent_trace:
            for step in st.session_state.agent_trace:
                st.markdown(f"**Agent:** `{step.get('agent')}`")
                st.json(step.get("output"))
                st.divider()
        else:
            st.info("No agent activity yet.")

# Attribution (encoded)
import base64
_a = base64.b64decode("TWFkZSBieSBWYWliaGF2IEd1cHRh").decode()
st.markdown(f"<div style='position: fixed; bottom: 10px; right: 10px; font-size: 14px; color: #666; opacity: 0.8;'>{_a}</div>", unsafe_allow_html=True)
