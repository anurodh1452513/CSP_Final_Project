import time

class ForensicLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()
        response = self.get_response(request)

        if request.path.startswith('/api/'):
            duration = time.time() - start_time
            user = request.user if request.user.is_authenticated else None

            from scans.models import SystemLog
            SystemLog.objects.create(
                user=user,
                action=f"{request.method}: {request.path}",
                details=f"Status: {response.status_code} | Duration: {duration:.2f}s",
                ip_address=self.get_client_ip(request),
                level='INFO' if response.status_code < 400 else 'WARNING'
            )
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip



