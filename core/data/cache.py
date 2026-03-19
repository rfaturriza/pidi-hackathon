"""
Cache Manager
Simple caching layer for stock data and screening results
"""

from typing import Dict, Optional, Any
from datetime import datetime, timedelta
import json
import logging

logger = logging.getLogger(__name__)


class SimpleCache:
    """
    Simple in-memory cache
    In production, use Redis or database
    """
    
    def __init__(self, default_ttl: int = 3600):
        """
        Initialize cache
        
        Args:
            default_ttl: Default time-to-live in seconds (1 hour)
        """
        self.cache: Dict[str, Dict] = {}
        self.default_ttl = default_ttl
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if expired/not found
        """
        if key not in self.cache:
            return None
        
        entry = self.cache[key]
        
        # Check if expired
        if datetime.now() > entry['expires_at']:
            del self.cache[key]
            return None
        
        logger.debug(f"Cache hit: {key}")
        return entry['value']
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        Set value in cache
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (uses default if None)
        """
        ttl = ttl or self.default_ttl
        expires_at = datetime.now() + timedelta(seconds=ttl)
        
        self.cache[key] = {
            'value': value,
            'expires_at': expires_at,
            'created_at': datetime.now()
        }
        
        logger.debug(f"Cache set: {key} (TTL: {ttl}s)")
    
    def delete(self, key: str) -> None:
        """Delete key from cache"""
        if key in self.cache:
            del self.cache[key]
            logger.debug(f"Cache delete: {key}")
    
    def clear(self) -> None:
        """Clear entire cache"""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def cleanup_expired(self) -> int:
        """
        Remove expired entries
        
        Returns:
            Number of entries removed
        """
        now = datetime.now()
        expired_keys = [
            key for key, entry in self.cache.items()
            if now > entry['expires_at']
        ]
        
        for key in expired_keys:
            del self.cache[key]
        
        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
        
        return len(expired_keys)
    
    def get_stats(self) -> Dict:
        """Get cache statistics"""
        return {
            "total_entries": len(self.cache),
            "cache_keys": list(self.cache.keys())
        }


class CacheManager:
    """Manager for caching stock data and screening results"""
    
    def __init__(self):
        # Different TTLs for different data types
        self.stock_data_cache = SimpleCache(default_ttl=3600)  # 1 hour
        self.screening_cache = SimpleCache(default_ttl=1800)   # 30 minutes
        self.search_cache = SimpleCache(default_ttl=7200)      # 2 hours
    
    def cache_stock_data(self, ticker: str, data: Dict) -> None:
        """Cache stock data"""
        key = f"stock_data:{ticker}"
        self.stock_data_cache.set(key, data)
    
    def get_stock_data(self, ticker: str) -> Optional[Dict]:
        """Get cached stock data"""
        key = f"stock_data:{ticker}"
        return self.stock_data_cache.get(key)
    
    def cache_screening_result(self, ticker: str, result: Dict) -> None:
        """Cache screening result"""
        key = f"screening:{ticker}"
        self.screening_cache.set(key, result)
    
    def get_screening_result(self, ticker: str) -> Optional[Dict]:
        """Get cached screening result"""
        key = f"screening:{ticker}"
        return self.screening_cache.get(key)
    
    def cache_search_results(self, query: str, results: list) -> None:
        """Cache search results"""
        key = f"search:{query.lower()}"
        self.search_cache.set(key, results)
    
    def get_search_results(self, query: str) -> Optional[list]:
        """Get cached search results"""
        key = f"search:{query.lower()}"
        return self.search_cache.get(key)
    
    def clear_all(self) -> None:
        """Clear all caches"""
        self.stock_data_cache.clear()
        self.screening_cache.clear()
        self.search_cache.clear()
    
    def cleanup_all_expired(self) -> Dict:
        """Cleanup expired entries in all caches"""
        return {
            "stock_data": self.stock_data_cache.cleanup_expired(),
            "screening": self.screening_cache.cleanup_expired(),
            "search": self.search_cache.cleanup_expired()
        }


# Singleton instance
_cache_manager = None


def get_cache() -> CacheManager:
    """Get singleton cache manager instance"""
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = CacheManager()
    return _cache_manager
