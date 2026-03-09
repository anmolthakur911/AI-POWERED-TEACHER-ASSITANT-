"""
LLM Client for AI Teacher Assistant
Handles Google Gemini API integration with error handling and retry logic
"""

from google import genai
from google.genai import types
import time
import sys
import os
from typing import Dict, Any, Optional

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config


class LLMClient:
    """Google Gemini LLM client with error handling and retry logic"""
    
    def __init__(self, api_key: str = None, model: str = None):
        """Initialize LLM client"""
        self.api_key = api_key or Config.GEMINI_API_KEY
        self.model_name = model or Config.GEMINI_MODEL
        
        if not self.api_key:
            raise ValueError("Gemini API key is required. Set GEMINI_API_KEY in .env file")
        
        # Initialize Gemini client
        self.client = genai.Client(api_key=self.api_key)
        
        # Configuration
        self.max_retries = 3
        self.retry_delay = 2  # seconds
        self.timeout = 60  # seconds
    
    def generate_completion(self, prompt: str, max_tokens: int = None, 
                          temperature: float = None, system_message: str = None) -> Dict[str, Any]:
        """
        Generate completion from Gemini
        
        Args:
            prompt: The user prompt
            max_tokens: Maximum tokens in response
            temperature: Creativity level (0.0 to 2.0)
            system_message: Optional system message to set context
        
        Returns:
            Dict with 'content', 'tokens_used', 'model', and 'success'
        """
        max_tokens = max_tokens or Config.MAX_TOKENS
        temperature = temperature if temperature is not None else Config.TEMPERATURE
        
        # Build the full prompt with system message if provided
        full_prompt = prompt
        if system_message:
            full_prompt = f"{system_message}\n\n{prompt}"
        
        # Retry logic
        for attempt in range(self.max_retries):
            try:
                start_time = time.time()
                
                # Make API call using the new google.genai client
                # Ensure model name has 'models/' prefix if not already present
                model_id = self.model_name if self.model_name.startswith('models/') else f'models/{self.model_name}'
                
                response = self.client.models.generate_content(
                    model=model_id,
                    contents=full_prompt,
                    config=types.GenerateContentConfig(
                        temperature=temperature,
                        max_output_tokens=max_tokens,
                    )
                )
                
                response_time = time.time() - start_time
                
                # Extract response text safely
                content = response.text if response.text else ""
                
                if not content:
                    # Check for blocking or other issues
                    return self._error_response("Empty response received from API")
                
                # Estimate tokens (Gemini doesn't always provide exact count)
                tokens_used = self.estimate_tokens(full_prompt + content)
                
                return {
                    'success': True,
                    'content': content,
                    'tokens_used': tokens_used,
                    'model': self.model_name,
                    'response_time': response_time,
                    'error': None
                }
            
            except Exception as e:
                error_str = str(e).lower()
                
                # Check for rate limit errors
                if 'quota' in error_str or 'rate limit' in error_str or '429' in error_str:
                    if attempt < self.max_retries - 1:
                        wait_time = self.retry_delay * (attempt + 1)
                        print(f"⚠️  Rate limit hit. Retrying in {wait_time}s...")
                        time.sleep(wait_time)
                    else:
                        return self._error_response(f"Rate limit exceeded: {str(e)}")
                
                # Check for API errors
                elif 'api' in error_str or 'service' in error_str or '500' in error_str or '503' in error_str:
                    if attempt < self.max_retries - 1:
                        wait_time = self.retry_delay * (attempt + 1)
                        print(f"⚠️  API error. Retrying in {wait_time}s...")
                        time.sleep(wait_time)
                    else:
                        return self._error_response(f"API error: {str(e)}")
                
                # Check for timeout errors
                elif 'timeout' in error_str:
                    if attempt < self.max_retries - 1:
                        print(f"⚠️  Request timeout. Retrying...")
                        time.sleep(self.retry_delay)
                    else:
                        return self._error_response(f"Request timeout: {str(e)}")
                
                # Check for invalid request errors
                elif 'invalid' in error_str or 'blocked' in error_str or '400' in error_str:
                    # Don't retry on invalid requests or blocked content
                    return self._error_response(f"Invalid request or blocked content: {str(e)}")
                
                # Unknown error
                else:
                    if attempt < self.max_retries - 1:
                        print(f"⚠️  Unexpected error. Retrying...")
                        time.sleep(self.retry_delay)
                    else:
                        return self._error_response(f"Unexpected error: {str(e)}")
        
        return self._error_response("Max retries exceeded")

    
    def _error_response(self, error_message: str) -> Dict[str, Any]:
        """Create error response"""
        return {
            'success': False,
            'content': None,
            'tokens_used': 0,
            'model': self.model_name,
            'response_time': 0,
            'error': error_message
        }
    
    def test_connection(self) -> bool:
        """Test API connection"""
        try:
            response = self.generate_completion(
                prompt="Say 'Hello' if you can read this.",
                max_tokens=10,
                temperature=0
            )
            if not response['success']:
                print(f"Error: {response['error']}")
            return response['success']
        except Exception as e:
            print(f"✗ Connection test failed: {e}")
            return False
    
    def estimate_tokens(self, text: str) -> int:
        """
        Rough estimation of tokens in text
        (Actual tokenization is more complex, this is approximate)
        """
        # Rough estimate: ~4 characters per token
        return len(text) // 4
    
    def validate_prompt_length(self, prompt: str, max_tokens: int = None) -> bool:
        """Check if prompt + response will fit in context window"""
        max_tokens = max_tokens or Config.MAX_TOKENS
        
        # Gemini 1.5 Flash has a large context window (1M tokens)
        # Gemini 1.5 Pro also has 1M tokens
        # Gemini 1.0 Pro has 32k tokens
        if '1.5' in self.model_name:
            context_limit = 1000000  # 1M tokens
        else:
            context_limit = 32000  # 32k tokens for older models
        
        estimated_prompt_tokens = self.estimate_tokens(prompt)
        
        return (estimated_prompt_tokens + max_tokens) < context_limit


# Test function
if __name__ == "__main__":
    print("Testing LLM Client...")
    
    try:
        client = LLMClient()
        print(f"✓ LLM Client initialized with model: {client.model_name}")
        
        # Test connection
        print("\nTesting API connection...")
        if client.test_connection():
            print("✓ API connection successful!")
            
            # Test a simple completion
            print("\nTesting completion generation...")
            response = client.generate_completion(
                prompt="Explain the Pythagorean theorem in one sentence.",
                max_tokens=100,
                system_message="You are a helpful math teacher."
            )
            
            if response['success']:
                print(f"✓ Completion generated successfully!")
                print(f"  Response: {response['content']}")
                print(f"  Tokens used (estimated): {response['tokens_used']}")
                print(f"  Response time: {response['response_time']:.2f}s")
            else:
                print(f"✗ Completion failed: {response['error']}")
        else:
            print("✗ API connection failed")
    
    except Exception as e:
        print(f"✗ Error: {e}")
        print("\nMake sure to:")
        print("1. Copy .env.example to .env")
        print("2. Add your Gemini API key to .env")
