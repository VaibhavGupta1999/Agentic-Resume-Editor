import chromadb
from chromadb.utils import embedding_functions
import os

class EmbeddingsManager:
    def __init__(self):
        self.client = chromadb.Client()
        # Use OpenAI or default Sentence Transformers
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if openai_api_key:
            self.ef = embedding_functions.OpenAIEmbeddingFunction(
                api_key=openai_api_key,
                model_name="text-embedding-3-small"
            )
        else:
            self.ef = embedding_functions.DefaultEmbeddingFunction()
        
        self.collection = self.client.get_or_create_collection(
            name="resume_skills",
            embedding_function=self.ef
        )

    def add_texts(self, texts: list, metadatas: list, ids: list):
        self.collection.add(
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )

    def query(self, query_text: str, n_results: int = 5):
        return self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
