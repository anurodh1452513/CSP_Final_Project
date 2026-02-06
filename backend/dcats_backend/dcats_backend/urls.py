from django.contrib import admin
from django.urls import path, include
print("URLS LOADING: dcats_backend/urls.py")
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView, TokenObtainPairView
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
# from scans.models import SystemSettings  <-- Remove or keep if needed, but ensure it's loaded correctly
from users.views import GoogleLoginView, GithubLoginView, MicrosoftLoginView

@api_view(['POST'])
@permission_classes([AllowAny])
def optimized_token_obtain_pair(request):
    """Optimized login endpoint with 2FA support and role mapping"""
    print(f"DEBUG: Received {request.method} request at /api/token/")
    email = request.data.get('email') or request.data.get('username')
    password = request.data.get('password')
    requested_role = (request.data.get('role') or '').upper()
    print(f"DEBUG: Login attempt for email: {email}")
    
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
        setattr(user, 'role', requested_role)
        user.save(update_fields=['role'])
        user_role = requested_role
    
    # For admin users, ensure they have the correct role
    if is_admin and user_role != 'ADMIN':
        setattr(user, 'role', 'ADMIN')
        user.save(update_fields=['role'])
        user_role = 'ADMIN'
    
    # Track last login IP
    from logs.utils import get_client_ip
    setattr(user, 'last_login_ip', get_client_ip(request))
    user.save(update_fields=['last_login_ip'])
    
    # Check for 2FA requirement
    try:
        from scans.models import SystemSettings
        settings_obj = SystemSettings.load()
    except (ImportError, Exception) as e:
        # Fallback if scans app is not fully loaded or circular import
        settings_obj = None
    
    require_2fa = False
    if settings_obj:
        require_2fa = (
            user.two_factor_enabled or
            (settings_obj.enable_2fa and (
                (user_role == 'INVESTIGATOR' and settings_obj.enforce_2fa_investigator) or
                (user_role == 'USER' and settings_obj.enforce_2fa_user)
            ))
        )
    
    if require_2fa and not user.two_factor_enabled:
        from users.utils import send_email_otp
        send_email_otp(user)
        
        return Response({
            'two_factor_required': True,
            'email': user.email,
            'is_email_otp': True
        })
    
    # Generate tokens directly
    refresh = RefreshToken.for_user(user)
    tokens = {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user': {
            'id': getattr(user, 'id', None),
            'email': getattr(user, 'email', ''),
            'role': user_role,
            'is_admin': is_admin,
            'is_superuser': getattr(user, 'is_superuser', False),
            'is_staff': getattr(user, 'is_staff', False)
        }
    }
    
    # Log successful login
    from logs.utils import log_user_login
    log_user_login(user, request, login_method='EMAIL', success=True, 
                  details={'role': user_role, 'requested_role': requested_role})
    
    return Response(tokens, status=status.HTTP_200_OK)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/token/", optimized_token_obtain_pair, name="token_obtain_pair"),
    path("api/token/google/", GoogleLoginView.as_view({'post': 'google_login'}), name="token_obtain_google"),
    path("api/token/github/", GithubLoginView.as_view({'post': 'github_login'}), name="token_obtain_github"),
    path("api/token/microsoft/", MicrosoftLoginView.as_view({'post': 'microsoft_login'}), name="token_obtain_microsoft"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    
    # Apps
    path("api/v1/users/", include("users.urls")),
    path("api/v1/scans/", include("scans.urls")),
    path("api/v1/cases/", include("cases.urls")),
    path("api/v1/reports/", include("reports.urls")),
    path("api/v1/osint/", include("osint.urls")),
    path("api/v1/logs/", include("logs.urls")),
    path("api/v1/ai_scan/", include("ai_scan.urls")),

    # Standalone Views from Scans App (Matching Frontend API)
    path("api/v1/dashboard/", DashboardView.as_view(), name="dashboard"),
    path("api/v1/admin/stats/", AdminStatsView.as_view(), name="admin_stats"),
    path("api/v1/admin/settings/", SystemSettingsView.as_view(), name="system_settings"),
    path("api/v1/logs/", SystemLogViewSet.as_view({'get': 'list'}), name="system_logs"),
    
    # PPO-1.0 Elite-Tier Endpoints
    # path("api/meta/ppo-doctrine/", lambda request: __import__('ai_scan.ppo_views', fromlist=['PPODoctrineView']).PPODoctrineView.as_view()(request), name="ppo_doctrine"),
    # path("api/meta/ppo-doctrine/verify/", lambda request: __import__('ai_scan.ppo_views', fromlist=['PPODoctrineVerifyView']).PPODoctrineVerifyView.as_view()(request), name="ppo_doctrine_verify"),
]



