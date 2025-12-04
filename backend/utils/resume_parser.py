import fitz  # PyMuPDF
import docx2txt
import json
from typing import Dict, Any

class ResumeParser:
    @staticmethod
    def parse_pdf(file_path: str) -> str:
        """Extract text from PDF file."""
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            text += page.get_text()
        return text

    @staticmethod
    def parse_docx(file_path: str) -> str:
        """Extract text from DOCX file."""
        return docx2txt.process(file_path)

    @staticmethod
    def parse_to_json(text: str) -> Dict[str, Any]:
        """
        Naive parsing of resume text into sections.
        In a real production system, this would use an LLM or more sophisticated regex.
        For this assignment, we'll do a basic split or just return the full text 
        if structure isn't easily inferable without an LLM.
        
        We will return a structure that the agents can refine.
        """
        # Placeholder for more advanced parsing logic
        # For now, we'll just wrap the text in a general structure
        return {
            "full_text": text,
            "sections": {
                "summary": "",
                "experience": "",
                "education": "",
                "skills": "",
                "projects": ""
            },
            "metadata": {
                "parsed_length": len(text)
            }
        }

    @staticmethod
    def parse_file(file_path: str, file_type: str) -> Dict[str, Any]:
        if file_type.lower() == "pdf":
            text = ResumeParser.parse_pdf(file_path)
        elif file_type.lower() in ["docx", "doc"]:
            text = ResumeParser.parse_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
        
        return ResumeParser.parse_to_json(text)
