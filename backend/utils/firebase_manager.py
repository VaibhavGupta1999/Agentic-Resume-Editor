import os
import firebase_admin
from firebase_admin import credentials, firestore
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

class FirebaseManager:
    def __init__(self):
        # Check if Firebase is already initialized
        if not firebase_admin._apps:
            # For development, use environment variable for credentials
            cred_path = os.environ.get("FIREBASE_CREDENTIALS_PATH")
            if cred_path and os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
            else:
                # Skip Firebase if credentials not found (offline mode)
                print("Warning: Firebase credentials not found. Running without Firebase.")
                self.db = None
                return
        
        self.db = firestore.client()
    
    def save_conversation(self, user_id: str, conversation_id: str, message: Dict[str, Any]) -> bool:
        """Save a conversation message to Firebase"""
        if not self.db:
            return False
        
        try:
            doc_ref = self.db.collection('conversations').document(user_id).collection('chats').document(conversation_id)
            doc_ref.set({
                'messages': firestore.ArrayUnion([{
                    'timestamp': datetime.now().isoformat(),
                    'role': message.get('role'),
                    'content': message.get('content'),
                    'agent_trace': message.get('agent_trace', [])
                }]),
                'updated_at': datetime.now().isoformat()
            }, merge=True)
            return True
        except Exception as e:
            print(f"Error saving conversation: {e}")
            return False
    
    def get_conversations(self, user_id: str, conversation_id: str) -> List[Dict[str, Any]]:
        """Retrieve conversation history"""
        if not self.db:
            return []
        
        try:
            doc_ref = self.db.collection('conversations').document(user_id).collection('chats').document(conversation_id)
            doc = doc_ref.get()
            if doc.exists:
                return doc.to_dict().get('messages', [])
            return []
        except Exception as e:
            print(f"Error retrieving conversations: {e}")
            return []
    
    def save_resume_version(self, user_id: str, resume_id: str, version_data: Dict[str, Any]) -> str:
        """Save a resume version"""
        if not self.db:
            return ""
        
        try:
            version_id = f"v_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            doc_ref = self.db.collection('resumes').document(user_id).collection('versions').document(version_id)
            doc_ref.set({
                'resume_id': resume_id,
                'version_id': version_id,
                'resume_text': version_data.get('resume_text', ''),
                'resume_json': version_data.get('resume_json', {}),
                'changes': version_data.get('changes', []),
                'timestamp': datetime.now().isoformat(),
                'created_by': version_data.get('created_by', 'user')
            })
            return version_id
        except Exception as e:
            print(f"Error saving resume version: {e}")
            return ""
    
    def get_versions(self, user_id: str, resume_id: str) -> List[Dict[str, Any]]:
        """Get all versions of a resume"""
        if not self.db:
            return []
        
        try:
            versions_ref = self.db.collection('resumes').document(user_id).collection('versions')
            docs = versions_ref.where('resume_id', '==', resume_id).order_by('timestamp', direction=firestore.Query.DESCENDING).stream()
            
            versions = []
            for doc in docs:
                data = doc.to_dict()
                data['version_id'] = doc.id
                versions.append(data)
            return versions
        except Exception as e:
            print(f"Error retrieving versions: {e}")
            return []
    
    def get_version_by_id(self, user_id: str, version_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific version"""
        if not self.db:
            return None
        
        try:
            doc_ref = self.db.collection('resumes').document(user_id).collection('versions').document(version_id)
            doc = doc_ref.get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            print(f"Error retrieving version: {e}")
            return None
