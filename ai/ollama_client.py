"""
Ollama Integration for Offline LLM Usage
"""

import requests
import json
from typing import Dict, Any


class OllamaClient:
    """Client for Ollama local LLM"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama2"):
        self.base_url = base_url.rstrip('/')
        self.model = model
    
    def generate(self, prompt: str, system_message: str = None, 
                max_tokens: int = 2000, temperature: float = 0.7) -> Dict[str, Any]:
        """
        Generate completion using Ollama
        
        Args:
            prompt: User prompt
            system_message: System context
            max_tokens: Maximum tokens
            temperature: Creativity level
        
        Returns:
            Dict with response content and metadata
        """
        try:
            # Build the full prompt
            full_prompt = prompt
            if system_message:
                full_prompt = f"{system_message}\n\n{prompt}"
            
            # Call Ollama API
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens
                    }
                },
                timeout=120
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'content': data.get('response', ''),
                    'model': self.model,
                    'tokens_used': data.get('eval_count', 0),
                    'provider': 'ollama'
                }
            else:
                return {
                    'success': False,
                    'error': f"Ollama API error: {response.status_code}",
                    'content': '',
                    'tokens_used': 0
                }
        
        except requests.exceptions.ConnectionError:
            return {
                'success': False,
                'error': "Cannot connect to Ollama. Make sure Ollama is running (ollama serve)",
                'content': '',
                'tokens_used': 0
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Ollama error: {str(e)}",
                'content': '',
                'tokens_used': 0
            }
    
    def list_models(self) -> list:
        """List available Ollama models"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
            return []
        except:
            return []
    
    def is_available(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
