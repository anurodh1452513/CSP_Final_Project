# Data validation middleware
from django.http import JsonResponse
from django.core.cache import cache
import logging
import time

logger = logging.getLogger(__name__)

class DataValidationMiddleware:
    """Validate API responses to prevent stale/incorrect data"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Only validate API responses
        if not request.path.startswith('/api/'):
            return response
        
        # Validate dashboard data
        if request.path == '/api/v1/dashboard/':
            return self.validate_dashboard_response(response)
        
        return response
    
    def validate_dashboard_response(self, response):
        """Validate dashboard API response"""
        if response.status_code != 200:
            return response
        
        try:
            data = response.data
            
            # Check for inconsistent data
            if 'metrics' in data:
                metrics = data['metrics']
                
                # Validate AI scores
                if metrics.get('ai_detected', 0) > 0:
                    total_scans = metrics.get('total_scans', 0)
                    ai_detected = metrics.get('ai_detected', 0)
                    
                    if ai_detected > total_scans:
                        logger.warning("⚠️ Inconsistent metrics: ai_detected > total_scans")
                        # Fix the data
                        metrics['ai_detected'] = min(ai_detected, total_scans)
                
                # Add timestamp if missing
                if 'timestamp' not in data:
                    data['timestamp'] = time.time()
                
                # Add cache invalidation header
                response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
                response['Pragma'] = 'no-cache'
                response['Expires'] = '0'
            
            return response
            
        except Exception as e:
            logger.error(f"Data validation error: {e}")
            return response

class StaleDataProtectionMiddleware:
    """Prevent serving stale data"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Add no-cache headers to all API responses
        response = self.get_response(request)
        
        if request.path.startswith('/api/'):
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
            response['X-Content-Timestamp'] = str(time.time())
        
        return response
