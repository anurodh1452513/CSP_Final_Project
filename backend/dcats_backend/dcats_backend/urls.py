from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, get_user_model
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
from django.core.cache import cache
from django.conf import settings
import pyotp

from scans.views import DashboardView, AdminStatsView, SystemSettingsView, SystemLogViewSet
from users.views import GoogleLoginView

@api_view(['POST'])
@permission_classes([AllowAny])
def optimized_token_obtain_pair(request):
    """Optimized login endpoint with 2FA support and role mapping"""
    email = request.data.get('email') or request.data.get('username')
    password = request.data.get('password')
    requested_role = (request.data.get('role') or '').upper()
    
    if not email or not password:
        return Response({'error': 'Email/username and password required'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Authenticate the user
    user = authenticate(request, username=email, password=password)
    
    if user is None:
        from logs.utils import log_failed_login
        log_failed_login(email, request, reason='Invalid credentials', login_method='EMAIL')
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    
    # Get user role and check admin status
    user_role = getattr(user, 'role', 'USER').upper()
    is_admin = user_role == 'ADMIN' or user.is_superuser or user.is_staff
    
    # Only allow role changes for non-admin users
    if not is_admin and requested_role in ['USER', 'INVESTIGATOR'] and user_role != requested_role:
        user.role = requested_role
        user.save(update_fields=['role'])
        user_role = requested_role
    
    # For admin users, ensure they have the correct role
    if is_admin and user_role != 'ADMIN':
        user.role = 'ADMIN'
        user.save(update_fields=['role'])
        user_role = 'ADMIN'
    
    # Track last login IP
    from logs.utils import get_client_ip
    user.last_login_ip = get_client_ip(request)
    user.save(update_fields=['last_login_ip'])
    
    # Check 2FA Enforcement
    from scans.models import SystemSettings
    settings_obj = SystemSettings.load()
    
    enforce_2fa = False
    if is_admin:
        enforce_2fa = True # Admins always enforced
    elif user_role in ['INVESTIGATOR', 'USER']:
        enforce_2fa = True
        
    # Determine if 2FA (TOTP or Email OTP) is required
    is_email_otp = False
    if enforce_2fa:
        if user_role in ['USER', 'INVESTIGATOR']:
            from users.utils import send_email_otp
            send_email_otp(user)
            is_email_otp = True
        
    if enforce_2fa or user.two_factor_enabled:
        # Determine if setup is needed
        setup_required = False
        qr_code = None
        
        if not is_email_otp:
            if not user.two_factor_secret or not user.two_factor_enabled:
                # If enforced but not enabled/secret, we need setup
                if enforce_2fa:
                    from users.utils import generate_qr_code
                    qr_code = generate_qr_code(user)
                    setup_required = True
                
        # Log partial login (2FA pending)
        from logs.utils import log_user_login
        log_user_login(user, request, login_method='EMAIL', success=False, 
                      details={'status': '2FA_PENDING', 'role': user_role, 'method': 'EMAIL_OTP' if is_email_otp else 'TOTP'})
        
        return Response({
            'two_factor_required': True,
            'setup_required': setup_required,
            'qr_code': qr_code,
            'email': user.email,
            'message': 'A verification code has been sent to your email.' if is_email_otp else ('Two-factor authentication setup required.' if setup_required else 'Two-factor authentication required.'),
            'is_email_otp': is_email_otp,
            'debug_otp': user.email_otp if (settings.DEBUG and is_email_otp) else None
        }, status=status.HTTP_200_OK)

    # Log successful login
    from logs.utils import log_user_login
    log_user_login(user, request, login_method='EMAIL', success=True, 
                  details={'role': user_role, 'requested_role': requested_role})

    # Generate tokens
    refresh = RefreshToken.for_user(user)
    tokens = {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user': {
            'id': user.id,
            'email': user.email,
            'role': user_role,
            'full_name': getattr(user, 'full_name', '')
        }
    }
    
    return Response(tokens, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([AllowAny])
def verify_login_2fa(request):
    """Step 2 of login: Verify TOTP code"""
    email = request.data.get('email')
    code = request.data.get('code')
    
    if not email or not code:
        return Response({'error': 'Email and code required'}, status=status.HTTP_400_BAD_REQUEST)
        
    User = get_user_model()
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Allow verification if secret exists (even if not enabled yet, for setup flow)
    if not user.two_factor_enabled and not user.two_factor_secret:
         return Response({'error': '2FA not initialized for this user'}, status=status.HTTP_400_BAD_REQUEST)

    user_role = getattr(user, 'role', 'USER').upper()
    is_verified = False
    verification_method = 'UNKNOWN'

    # 1. Check Email OTP first (for USER/INVESTIGATOR)
    if user.email_otp:
        from users.utils import verify_email_otp
        if verify_email_otp(user, code):
            is_verified = True
            verification_method = 'EMAIL_OTP'

    # 2. Check TOTP (for Admin or users with it enabled)
    if not is_verified and user.two_factor_secret:
        import pyotp
        totp = pyotp.TOTP(user.two_factor_secret)
        if totp.verify(code, valid_window=1):
            is_verified = True
            verification_method = 'TOTP'
            # Enable 2FA if not already enabled (First-time setup completion)
            if not user.two_factor_enabled:
                user.two_factor_enabled = True
                user.save(update_fields=['two_factor_enabled'])

    if is_verified:
        # Success - Generate tokens
        from logs.utils import get_client_ip
        user.last_login_ip = get_client_ip(request)
        user.save(update_fields=['last_login_ip'])
        
        # Log successful 2FA verification and login
        from logs.utils import log_user_login
        log_user_login(user, request, login_method='2FA', success=True, 
                      details={'role': user_role, 'verification_method': verification_method})
        
        refresh = RefreshToken.for_user(user)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': {
                'id': user.id,
                'email': user.email,
                'role': user_role
            }
        })
    else:
        # Log failed 2FA attempt
        from logs.utils import log_failed_login
        log_failed_login(user.email, request, reason='Invalid 2FA code', login_method='2FA')
        return Response({'error': 'Invalid 2FA code'}, status=status.HTTP_401_UNAUTHORIZED)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/token/", optimized_token_obtain_pair, name="token_obtain_pair"),
    path("api/token/google/", GoogleLoginView.as_view({'post': 'google_login'}), name="token_obtain_google"),
    path("api/token/verify-2fa/", verify_login_2fa, name="verify_login_2fa"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    
    # Apps
    path("api/v1/users/", include("users.urls")),
    path("api/v1/scans/", include("scans.urls")),
    path("api/v1/cases/", include("cases.urls")),
    path("api/v1/reports/", include("reports.urls")),
    path("api/v1/osint/", include("osint.urls")),
    path("api/v1/logs/", include("logs.urls")),

    # Standalone Views from Scans App (Matching Frontend API)
    path("api/v1/dashboard/", DashboardView.as_view(), name="dashboard"),
    path("api/v1/admin/stats/", AdminStatsView.as_view(), name="admin_stats"),
    path("api/v1/admin/settings/", SystemSettingsView.as_view(), name="system_settings"),
    path("api/v1/logs/", SystemLogViewSet.as_view({'get': 'list'}), name="system_logs"), 
]
