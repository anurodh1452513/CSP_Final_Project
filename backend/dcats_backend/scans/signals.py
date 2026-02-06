from django.contrib.auth.signals import user_logged_in, user_login_failed, user_logged_out
from django.dispatch import receiver
from scans.models import SystemLog

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    ip = request.META.get('REMOTE_ADDR') if request else 'Unknown IP'
    SystemLog.objects.create(
        user=user,
        action="User Login",
        details=f"Secure session initiated from {ip}",
        ip_address=ip if ip != 'Unknown IP' else None,
        level='INFO'
    )

@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    if user:
        ip = request.META.get('REMOTE_ADDR') if request else 'Unknown IP'
        SystemLog.objects.create(
            user=user,
            action="User Logout",
            details=f"Session terminated normally.",
            ip_address=ip if ip != 'Unknown IP' else None,
            level='INFO'
        )

@receiver(user_login_failed)
def log_user_login_failed(sender, credentials, request, **kwargs):
    ip = request.META.get('REMOTE_ADDR') if request else 'Unknown IP'
    SystemLog.objects.create(
        action="Failed Login Attempt",
        details=f"Unauthorized access attempt with username: {credentials.get('username')}",
        ip_address=ip if ip != 'Unknown IP' else None,
        level='WARNING'
    )



