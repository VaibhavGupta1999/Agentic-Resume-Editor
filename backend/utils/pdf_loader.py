import pdfplumber
import json
from typing import Dict, Any

def load_pdf_as_text(filepath: str) -> str:
    """Extract all text from a PDF file."""
    text = ""
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        raise Exception(f"Error loading PDF: {str(e)}")
    
    return text.strip()

def convert_text_resume_to_json(text: str) -> Dict[str, Any]:
    """
    Convert extracted resume text into a structured JSON format.
    This is a simple parser - in production, use an LLM for better parsing.
    """
    # Basic structure
    resume_json = {
        "personal_info": {},
        "summary": "",
        "experience": [],
        "education": [],
        "skills": [],
        "raw_text": text
    }
    
    # Simple heuristic parsing (you can enhance this with LLM)
    lines = text.split('\n')
    
    # Try to extract name (usually first line)
    if lines:
        resume_json["personal_info"]["name"] = lines[0].strip()
    
    # Store the full text for now
    resume_json["summary"] = text[:500]  # First 500 chars as summary
    
    return resume_json
