import logging
from django.utils import timezone

logger = logging.getLogger('admin_logger')

class AdminAccessLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Check if the request is for the admin site
        if request.path.startswith('/admin/'):
            user = request.user
            username = user.username if user.is_authenticated else 'Anonymous'
            
            log_message = (
                f"Admin Access - User: {username}, "
                f"Path: {request.path}, "
                f"Method: {request.method}, "
                f"Status: {response.status_code}, "
                f"IP: {self.get_client_ip(request)}"
            )
            
            if user.is_authenticated:
                logger.info(log_message)
            else:
                logger.warning(f"Unauthorized {log_message}")
        
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip



