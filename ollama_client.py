import requests
import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")

def generate_response(system_prompt, user_message):
    """GPU-accelerated LLM response"""
    print("🤔 Thinking (GPU)...")
    
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": f"{system_prompt}\n\nUser: {user_message}\n\nAssistant:",
                "stream": False,
                "temperature": 0.7,
                "options": {
                    "num_gpu": 99,
                    "num_thread": 4
                }
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            text = result.get("response", "").strip()
            print(f"Jarvis: {text}")
            return text
        else:
            return "I'm having trouble thinking right now."
            
    except requests.exceptions.ConnectionError:
        print("❌ Ollama not running!")
        print("   Start it with: ollama serve")
        return "I need Ollama running."
    except Exception as e:
        print(f"Error: {e}")
        return "Something went wrong."