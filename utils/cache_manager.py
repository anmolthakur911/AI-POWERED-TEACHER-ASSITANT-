"""
Cache Manager for Offline Mode
Handles caching of AI responses for offline access
"""

import json
import hashlib
import os
from datetime import datetime, timedelta
from typing import Any, Optional
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config


class CacheManager:
    """Manages caching for offline mode"""
    
    def __init__(self, cache_dir: str = None):
        """Initialize cache manager"""
        self.cache_dir = cache_dir or Config.CACHE_DIR
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def _generate_cache_key(self, request_type: str, params: dict) -> str:
        """Generate unique cache key from request parameters"""
        # Create a stable string representation
        param_str = json.dumps(params, sort_keys=True)
        combined = f"{request_type}:{param_str}"
        
        # Hash it for a clean filename
        return hashlib.md5(combined.encode()).hexdigest()
    
    def get(self, request_type: str, params: dict) -> Optional[Any]:
        """Get cached response if available and not expired"""
        if not Config.CACHE_ENABLED:
            return None
        
        cache_key = self._generate_cache_key(request_type, params)
        cache_file = os.path.join(self.cache_dir, f"{cache_key}.json")
        
        if not os.path.exists(cache_file):
            return None
        
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            # Check expiration
            expires_at = datetime.fromisoformat(cache_data['expires_at'])
            if datetime.now() > expires_at:
                # Cache expired, delete it
                os.remove(cache_file)
                return None
            
            return cache_data['response']
        
        except Exception as e:
            print(f"Error reading cache: {e}")
            return None
    
    def set(self, request_type: str, params: dict, response: Any, ttl: int = None):
        """Cache a response"""
        if not Config.CACHE_ENABLED:
            return
        
        ttl = ttl or Config.CACHE_TTL
        cache_key = self._generate_cache_key(request_type, params)
        cache_file = os.path.join(self.cache_dir, f"{cache_key}.json")
        
        cache_data = {
            'request_type': request_type,
            'params': params,
            'response': response,
            'created_at': datetime.now().isoformat(),
            'expires_at': (datetime.now() + timedelta(seconds=ttl)).isoformat()
        }
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error writing cache: {e}")
    
    def clear_expired(self):
        """Clear all expired cache entries"""
        if not os.path.exists(self.cache_dir):
            return
        
        cleared_count = 0
        for filename in os.listdir(self.cache_dir):
            if not filename.endswith('.json'):
                continue
            
            cache_file = os.path.join(self.cache_dir, filename)
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                
                expires_at = datetime.fromisoformat(cache_data['expires_at'])
                if datetime.now() > expires_at:
                    os.remove(cache_file)
                    cleared_count += 1
            except Exception:
                # If we can't read it, delete it
                try:
                    os.remove(cache_file)
                    cleared_count += 1
                except Exception:
                    pass
        
        return cleared_count
    
    def clear_all(self):
        """Clear all cache entries"""
        if not os.path.exists(self.cache_dir):
            return 0
        
        cleared_count = 0
        for filename in os.listdir(self.cache_dir):
            if filename.endswith('.json'):
                try:
                    os.remove(os.path.join(self.cache_dir, filename))
                    cleared_count += 1
                except Exception:
                    pass
        
        return cleared_count
    
    def get_cache_stats(self) -> dict:
        """Get cache statistics"""
        if not os.path.exists(self.cache_dir):
            return {'total': 0, 'valid': 0, 'expired': 0}
        
        total = 0
        valid = 0
        expired = 0
        
        for filename in os.listdir(self.cache_dir):
            if not filename.endswith('.json'):
                continue
            
            total += 1
            cache_file = os.path.join(self.cache_dir, filename)
            
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                
                expires_at = datetime.fromisoformat(cache_data['expires_at'])
                if datetime.now() > expires_at:
                    expired += 1
                else:
                    valid += 1
            except Exception:
                expired += 1
        
        return {'total': total, 'valid': valid, 'expired': expired}


# Test function
if __name__ == "__main__":
    print("Testing Cache Manager...")
    
    cache = CacheManager()
    print(f"✓ Cache manager initialized at {cache.cache_dir}")
    
    # Test caching
    test_params = {'subject': 'Math', 'topic': 'Algebra'}
    test_response = {'content': 'This is a test lesson plan'}
    
    cache.set('lesson_plan', test_params, test_response, ttl=10)
    print("✓ Test data cached")
    
    retrieved = cache.get('lesson_plan', test_params)
    if retrieved:
        print("✓ Cache retrieval successful")
    
    stats = cache.get_cache_stats()
    print(f"✓ Cache stats: {stats}")
