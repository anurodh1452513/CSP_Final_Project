# Cache management utilities
from django.core.cache import cache
from django.conf import settings
import hashlib
import time

def get_cache_key(user_id, endpoint):
    """Generate versioned cache key"""
    version_hash = hashlib.md5(str(settings.APP_VERSION).encode()).hexdigest()[:8]
    return f"{endpoint}_{user_id}_{version_hash}"

def clear_user_cache(user_id):
    """Clear all cache for a specific user"""
    patterns = [
        f"dashboard_stats_{user_id}",
        f"scan_list_{user_id}",
        f"recent_scans_{user_id}",
        f"user_scans_{user_id}"
    ]
    for pattern in patterns:
        cache.delete(pattern)

def validate_cache_data(cache_key, data):
    """Validate cached data integrity"""
    if not data:
        return False
    
    # Check for required fields
    required_fields = ['metrics', 'timestamp']
    if not all(field in data for field in required_fields):
        return False
    
    # Check data age (max 5 minutes)
    if 'timestamp' in data:
        age = time.time() - data['timestamp']
        if age > 300:  # 5 minutes
            return False
    
    return True

def set_cache_with_validation(cache_key, data, timeout=300):
    """Set cache with validation metadata"""
    data['timestamp'] = time.time()
    data['cache_version'] = settings.APP_VERSION
    cache.set(cache_key, data, timeout)
