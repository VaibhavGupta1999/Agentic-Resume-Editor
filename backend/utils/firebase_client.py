import firebase_admin
from firebase_admin import credentials, firestore
import os
from dotenv import load_dotenv

load_dotenv()

class FirebaseClient:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(FirebaseClient, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        # Check if already initialized to avoid errors
        if not firebase_admin._apps:
            # In production, use a service account file path from env
            cred_path = os.getenv("FIREBASE_CREDENTIALS_PATH")
            if cred_path and os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
            else:
                # For development/demo without keys, we might mock or warn
                print("WARNING: Firebase credentials not found. Firestore will not work.")
                self.db = None
                return

        self.db = firestore.client()

    def save_resume_version(self, user_id: str, resume_data: dict):
        if not self.db:
            return None
        
        # Create a new document in 'resumes' collection
        doc_ref = self.db.collection("users").document(user_id).collection("resumes").document()
        doc_ref.set(resume_data)
        return doc_ref.id

    def get_resume_versions(self, user_id: str):
        if not self.db:
            return []
        
        docs = self.db.collection("users").document(user_id).collection("resumes").order_by("created_at", direction=firestore.Query.DESCENDING).stream()
        return [doc.to_dict() for doc in docs]

    def get_resume(self, user_id: str, resume_id: str):
        if not self.db:
            return None
        
        doc = self.db.collection("users").document(user_id).collection("resumes").document(resume_id).get()
        if doc.exists:
            return doc.to_dict()
        return None
