"""
Utility functions for logging user activities and security events.
"""
from logs.models import AuditLog, SecurityEvent


def get_client_ip(request):
    """
    Extract the client IP address from the request.
    Handles proxy headers (X-Forwarded-For) for accurate IP detection.
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        # X-Forwarded-For can contain multiple IPs, take the first one
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_user_agent(request):
    """
    Extract the user agent string from the request.
    """
    return request.META.get('HTTP_USER_AGENT', '')


def log_user_login(user, request, login_method='EMAIL', success=True, details=None):
    """
    Log a user login attempt with full metadata.
    
    Args:
        user: User instance (can be None for failed attempts)
        request: Django request object
        login_method: String indicating login method (EMAIL, GOOGLE, 2FA)
        success: Boolean indicating if login was successful
        details: Optional dict with additional details
    
    Returns:
        AuditLog instance
    """
    ip_address = get_client_ip(request)
    user_agent = get_user_agent(request)
    
    # Prepare changes/details dict
    changes = details or {}
    changes.update({
        'login_method': login_method,
        'success': success,
        'user_agent': user_agent,
    })
    
    # Create audit log entry
    audit_log = AuditLog.objects.create(
        action='LOGIN',
        user=user,
        ip_address=ip_address,
        user_agent=user_agent,
        changes=changes
    )
    
    return audit_log


def log_failed_login(email, request, reason='Invalid credentials', login_method='EMAIL'):
    """
    Log a failed login attempt as a security event.
    
    Args:
        email: Email address used in failed attempt
        request: Django request object
        reason: Reason for failure
        login_method: String indicating login method
    
    Returns:
        SecurityEvent instance
    """
    ip_address = get_client_ip(request)
    
    # Create security event
    security_event = SecurityEvent.objects.create(
        event_type='FAILED_LOGIN',
        severity='MEDIUM',
        description=f"Failed login attempt for {email}. Reason: {reason}. Method: {login_method}",
        ip_address=ip_address
    )
    
    return security_event


def log_logout(user, request):
    """
    Log a user logout event.
    
    Args:
        user: User instance
        request: Django request object
    
    Returns:
        AuditLog instance
    """
    ip_address = get_client_ip(request)
    user_agent = get_user_agent(request)
    
    audit_log = AuditLog.objects.create(
        action='LOGOUT',
        user=user,
        ip_address=ip_address,
        user_agent=user_agent,
        changes={'user_agent': user_agent}
    )
    
    return audit_log



