from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from ..utils.firebase_manager import FirebaseManager
import difflib

router = APIRouter()
firebase = FirebaseManager()

class CompareVersionsRequest(BaseModel):
    user_id: str = "default_user"
    version1_id: str
    version2_id: str

@router.get("/")
async def get_versions(user_id: str = "default_user", resume_id: str = "default"):
    """Get all versions of a resume"""
    versions = firebase.get_versions(user_id, resume_id)
    return {"versions": versions}

@router.get("/{version_id}")
async def get_version(version_id: str, user_id: str = "default_user"):
    """Get a specific version"""
    version = firebase.get_version_by_id(user_id, version_id)
    if not version:
        raise HTTPException(status_code=404, detail="Version not found")
    return version

@router.post("/compare")
async def compare_versions(request: CompareVersionsRequest):
    """Compare two resume versions and return diff"""
    version1 = firebase.get_version_by_id(request.user_id, request.version1_id)
    version2 = firebase.get_version_by_id(request.user_id, request.version2_id)
    
    if not version1 or not version2:
        raise HTTPException(status_code=404, detail="One or both versions not found")
    
    # Get resume texts
    text1 = version1.get('resume_text', '')
    text2 = version2.get('resume_text', '')
    
    # Generate diff
    diff = list(difflib.unified_diff(
        text1.splitlines(keepends=True),
        text2.splitlines(keepends=True),
        fromfile=f"Version {request.version1_id}",
        tofile=f"Version {request.version2_id}",
        lineterm=''
    ))
    
    # Create side-by-side comparison
    matcher = difflib.SequenceMatcher(None, text1, text2)
    similarity = matcher.ratio() * 100
    
    return {
        "version1": version1,
        "version2": version2,
        "diff": ''.join(diff),
        "similarity": round(similarity, 2),
        "changes_count": len([line for line in diff if line.startswith('+') or line.startswith('-')])
    }
