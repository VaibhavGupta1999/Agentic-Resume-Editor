from fastapi import APIRouter, UploadFile, File, HTTPException
from ..utils.resume_parser import ResumeParser
from ..utils.firebase_client import FirebaseClient
import shutil
import os
import uuid

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/")
async def upload_resume(file: UploadFile = File(...)):
    file_ext = file.filename.split(".")[-1].lower()
    if file_ext not in ["pdf", "docx", "doc"]:
        raise HTTPException(status_code=400, detail="Invalid file type")
    
    file_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}.{file_ext}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        parsed_data = ResumeParser.parse_file(file_path, file_ext)
        
        # Save to Firebase
        # In a real app, we'd get user_id from auth
        user_id = "test_user" 
        fb_client = FirebaseClient()
        if fb_client.db:
            fb_client.save_resume_version(user_id, parsed_data)
            
        return {"message": "Upload successful", "data": parsed_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup
        if os.path.exists(file_path):
            os.remove(file_path)
