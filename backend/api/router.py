from fastapi import APIRouter
from .chat import router as chat_router
from .upload import router as upload_router
from .pdf_operations import router as pdf_router
from .versions import router as versions_router

api_router = APIRouter()
api_router.include_router(chat_router, prefix="/chat", tags=["chat"])
api_router.include_router(upload_router, prefix="/upload", tags=["upload"])
api_router.include_router(pdf_router, prefix="/pdf", tags=["pdf"])
api_router.include_router(versions_router, prefix="/versions", tags=["versions"])

