from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import os
import uuid
import shutil

from ..utils.pdf_loader import load_pdf_as_text, convert_text_resume_to_json
from ..utils.pdf_exporter import export_json_to_pdf
from ..utils.resume_editor import update_resume_section

router = APIRouter()

# Temporary storage for resumes (in production, use database)
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# In-memory storage for demo (use database in production)
resume_store: Dict[str, Dict[str, Any]] = {}

class EditResumeRequest(BaseModel):
    resume_id: str
    section: str
    content: Any

@router.post("/upload_resume")
async def upload_resume(file: UploadFile = File(...)):
    """
    Upload a PDF resume, extract text, and convert to JSON.
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Save uploaded file
    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}.pdf")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # Extract text from PDF
        text = load_pdf_as_text(file_path)
        
        # Convert to JSON
        resume_json = convert_text_resume_to_json(text)
        
        # Store in memory
        resume_store[file_id] = resume_json
        
        return {
            "message": "Resume uploaded successfully",
            "resume_id": file_id,
            "resume_json": resume_json
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
    
    finally:
        # Cleanup uploaded file
        if os.path.exists(file_path):
            os.remove(file_path)

@router.post("/edit_resume")
async def edit_resume(request: EditResumeRequest):
    """
    Edit a specific section of the resume JSON.
    """
    resume_id = request.resume_id
    
    if resume_id not in resume_store:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    try:
        resume_json = resume_store[resume_id]
        updated_resume = update_resume_section(resume_json, request.section, request.content)
        resume_store[resume_id] = updated_resume
        
        return {
            "message": f"Section '{request.section}' updated successfully",
            "resume_json": updated_resume
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error editing resume: {str(e)}")

@router.get("/download_resume/{resume_id}")
async def download_resume(resume_id: str):
    """
    Download the resume as a PDF.
    """
    if resume_id not in resume_store:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    try:
        resume_json = resume_store[resume_id]
        output_path = os.path.join(OUTPUT_DIR, f"{resume_id}.pdf")
        
        export_json_to_pdf(resume_json, output_path)
        
        return FileResponse(
            path=output_path,
            media_type="application/pdf",
            filename=f"resume_{resume_id}.pdf"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating PDF: {str(e)}")
