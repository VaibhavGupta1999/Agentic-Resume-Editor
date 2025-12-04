import os
from groq import Groq
from typing import Optional, List, Dict, Any

class LLMClient:
    def __init__(self):
        self.api_key = os.environ.get("GROQ_API_KEY")
        if not self.api_key:
            # For development/testing if env var is missing, we might want to warn or error.
            # But let's assume it's there or will be provided.
            print("Warning: GROQ_API_KEY environment variable not set.")
        
        self.client = Groq(api_key=self.api_key)
        # Using Llama 3.3 70B - Currently supported on Groq
        # You can also use: "mixtral-8x7b-32768", "llama-3.1-8b-instant"
        self.model = "llama-3.3-70b-versatile"
        
    def run(self, prompt: str, system_message: str = "You are a helpful AI assistant.") -> str:
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6,
                max_tokens=4096,
                top_p=0.95,
                stream=False,
            )
            return completion.choices[0].message.content
        except Exception as e:
            print(f"Error calling Groq: {e}")
            return f"Error: {str(e)}"

    def get_client(self):
        return self.client
