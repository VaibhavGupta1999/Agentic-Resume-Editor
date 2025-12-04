from fpdf import FPDF
import os

def export_text_to_pdf(text: str, output_path: str) -> str:
    """
    Convert plain text resume to PDF.
    Returns the output path.
    """
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=11)
        
        # Split text into lines and add to PDF
        lines = text.split('\n')
        for line in lines:
            # Handle long lines by wrapping
            pdf.multi_cell(0, 5, line)
        
        pdf.output(output_path)
        return output_path
    
    except Exception as e:
        raise Exception(f"Error exporting to PDF: {str(e)}")

def export_json_to_pdf(json_data: dict, output_path: str) -> str:
    """Convert JSON resume to PDF."""
    from .resume_editor import json_to_text_resume
    
    text = json_to_text_resume(json_data)
    return export_text_to_pdf(text, output_path)
