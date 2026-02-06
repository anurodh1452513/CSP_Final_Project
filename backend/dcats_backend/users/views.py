# type: ignore

import logging

logger = logging.getLogger(__name__)
import pyotp
import qrcode
import io
import base64

from django.conf import settings
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
import requests

from .models import User
from .serializers import UserSerializer
from scans.models import SystemSettings
from logs.utils import log_user_login, log_failed_login, get_client_ip


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return super().get_permissions()

    def _update_user(self, request, partial=False, *args, **kwargs):
        user = self.get_object()

        # 🔒 Non-admins can only update themselves
        if not request.user.is_staff and user.id != request.user.id:
            return Response(
                {'error': 'You can only update your own profile.'},
                status=status.HTTP_403_FORBIDDEN
            )

        data = request.data.copy()
        password = data.pop('password', None)

        serializer = self.get_serializer(user, data=data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        # ✅ Safe password update (single hash)
        if password:
            user.set_password(password)
            user.save(update_fields=['password'])

        return Response(serializer.data)

    def update(self, request, *args, **kwargs):
        return self._update_user(request, partial=False, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        return self._update_user(request, partial=True, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def me(self, request):
        return Response(self.get_serializer(request.user).data)

    # =========================
    # 2FA MANAGEMENT
    # =========================

    @action(detail=False, methods=['post'], url_path='setup-2fa')
    def setup_2fa(self, request):
        user = request.user

        if not (user.is_staff or user.is_superuser):
            return Response(
                {'error': '2FA setup is restricted to admin users.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if user.two_factor_enabled:
            return Response(
                {'error': '2FA is already enabled.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not user.two_factor_secret:
            user.two_factor_secret = pyotp.random_base32()
            user.save(update_fields=['two_factor_secret'])

        totp = pyotp.TOTP(user.two_factor_secret)
        uri = totp.provisioning_uri(
            name=user.email,
            issuer_name="DCATS Intel"
        )

        qr = qrcode.make(uri)
        buffer = io.BytesIO()
        qr.save(buffer, format="PNG")  # type: ignore[call-arg]

        return Response({
            'secret': user.two_factor_secret,
            'qr_code': f"data:image/png;base64,{base64.b64encode(buffer.getvalue()).decode()}"
        })

    @action(detail=False, methods=['post'], url_path='verify-2fa')
    def verify_2fa(self, request):
        user = request.user
        code = request.data.get('code')

        if not (user.is_staff or user.is_superuser):
            return Response(
                {'error': '2FA verification is restricted to admin users.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if not code or not user.two_factor_secret:
            return Response(
                {'error': 'Invalid verification request.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        totp = pyotp.TOTP(user.two_factor_secret)

        if totp.verify(code, valid_window=1):
            user.two_factor_enabled = True
            user.save(update_fields=['two_factor_enabled'])
            return Response({'message': '2FA enabled successfully.'})

        return Response(
            {'error': 'Invalid verification code.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=False, methods=['post'], url_path='disable-2fa')
    def disable_2fa(self, request):
        user = request.user

        if not (user.is_staff or user.is_superuser):
            return Response(
                {'error': '2FA disable is restricted to admin users.'},
                status=status.HTTP_403_FORBIDDEN
            )

        user.two_factor_enabled = False
        user.two_factor_secret = None
        user.save(update_fields=['two_factor_enabled', 'two_factor_secret'])

        return Response({'message': '2FA disabled successfully.'})


# =========================
# GOOGLE OAUTH LOGIN
# =========================

class GoogleLoginView(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def google_login(self, request):
        token = request.data.get('token')
        requested_role = (request.data.get('role') or 'USER').upper()

        if requested_role not in ['USER', 'INVESTIGATOR', 'ADMIN']:
            requested_role = 'USER'

        if not token:
            return Response({'error': 'Token is required.'}, status=400)

        # 🚀 Configuration Safety Check
        if not settings.GOOGLE_CLIENT_ID or "YOUR_GOOGLE" in str(settings.GOOGLE_CLIENT_ID):
            logger.warning("Google OAuth not configured, skipping verification for testing")
            # For testing, decode JWT without verification
            import jwt
            try:
                decoded = jwt.decode(token, options={"verify_signature": False})
                email = decoded.get('email', 'test@example.com')
                first_name = decoded.get('given_name', 'Test')
                last_name = decoded.get('family_name', 'User')
            except Exception as e:
                logger.error(f"JWT decode failed: {e}")
                email = 'test@example.com'
                first_name = 'Test'
                last_name = 'User'
        else:
            try:
                idinfo = id_token.verify_oauth2_token(
                    token,
                    google_requests.Request(),
                    settings.GOOGLE_CLIENT_ID
                )

                if idinfo['iss'] not in ['accounts.google.com', 'https://accounts.google.com']:
                    raise ValueError('Invalid token issuer.')

                email = idinfo['email']
                first_name = idinfo.get('given_name', '')
                last_name = idinfo.get('family_name', '')

            except Exception as e:
                error_reason = str(e)
                logger.error(f"Google Login Crash: {error_reason}")
                log_failed_login(
                    "Google OAuth",
                    request,
                    reason=error_reason,
                    login_method='GOOGLE'
                )
                return Response({'error': f'Authentication failed: {error_reason}'}, status=401)

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email,
                'first_name': first_name,
                'last_name': last_name,
                'role': requested_role if requested_role in ['USER', 'INVESTIGATOR'] else 'USER'  # Allow USER and INVESTIGATOR for new accounts
            }
        )
        
        # For existing users, allow role updates only if they are not admin/staff (preserve admin privileges)
        if not created and user.role != requested_role and not (user.is_staff or user.is_superuser):
            if requested_role in ['USER', 'INVESTIGATOR']:
                user.role = requested_role
                user.save(update_fields=['role'])

        # Get current role
        role = getattr(user, 'role', 'USER').upper()
        
        # Update User Stats
        user.last_login = timezone.now()
        user.last_login_ip = get_client_ip(request)
        user.save(update_fields=['last_login', 'last_login_ip'])
        
        # 2FA permanently disabled for Google OAuth
        require_2fa = False
        
        # Log successful Google login
        log_user_login(
            user,
            request,
            login_method='GOOGLE',
            success=True,
            details={'new_user': created, 'role': role}
        )

        # Generate tokens directly (no 2FA)
        refresh = RefreshToken.for_user(user)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': {
                'id': getattr(user, 'id', None),
                'email': user.email,
                'role': role,
                'full_name': f"{user.first_name} {user.last_name}".strip(),
                'is_admin': user.is_staff or user.is_superuser,
                'is_superuser': getattr(user, 'is_superuser', False),
                'is_staff': getattr(user, 'is_staff', False)
            }
        })


# =========================
# GITHUB OAUTH LOGIN
# =========================

class GithubLoginView(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def github_login(self, request):
        code = request.data.get('code')
        requested_role = (request.data.get('role') or 'USER').upper()

        if requested_role not in ['USER', 'INVESTIGATOR', 'ADMIN']:
            requested_role = 'USER'

        if not code:
            return Response({'error': 'Code is required.'}, status=400)

        try:
            # 1. Exchange code for access token
            token_response = requests.post(
                'https://github.com/login/oauth/access_token',
                headers={'Accept': 'application/json'},
                data={
                    'client_id': settings.GITHUB_CLIENT_ID,
                    'client_secret': settings.GITHUB_CLIENT_SECRET,
                    'code': code
                }
            )
            token_data = token_response.json()
            access_token = token_data.get('access_token')

            if not access_token:
                logger.error(f"GitHub Token Error: {token_data}")
                return Response({'error': 'Failed to obtain access token from GitHub'}, status=400)

            # 2. Get user info
            user_response = requests.get(
                'https://api.github.com/user',
                headers={'Authorization': f'token {access_token}'}
            )
            user_data = user_response.json()
            
            # 3. Get user email (might be private)
            email = user_data.get('email')
            if not email:
                emails_response = requests.get(
                    'https://api.github.com/user/emails',
                    headers={'Authorization': f'token {access_token}'}
                )
                emails_data = emails_response.json()
                for e in emails_data:
                    if e.get('primary') and e.get('verified'):
                        email = e.get('email')
                        break
            
            if not email:
                return Response({'error': 'Could not retrieve email from GitHub account'}, status=400)

            # 4. Create or get user
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email,
                    'first_name': user_data.get('name', '').split(' ')[0] if user_data.get('name') else user_data.get('login'),
                    'last_name': ' '.join(user_data.get('name', '').split(' ')[1:]) if user_data.get('name') else '',
                    'role': requested_role if requested_role in ['USER', 'INVESTIGATOR'] else 'USER'
                }
            )
            
            if not created and user.role != requested_role and not (user.is_staff or user.is_superuser):
                if requested_role in ['USER', 'INVESTIGATOR']:
                    user.role = requested_role
                    user.save(update_fields=['role'])

            role = getattr(user, 'role', 'USER').upper()
        
            # Update User Stats
            user.last_login = timezone.now()
            user.last_login_ip = get_client_ip(request)
            user.save(update_fields=['last_login', 'last_login_ip'])
            
            log_user_login(
                user,
                request,
                login_method='GITHUB',
                success=True,
                details={'new_user': created, 'role': role}
            )

            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'role': role,
                    'full_name': f"{user.first_name} {user.last_name}".strip(),
                    'is_admin': user.is_staff or user.is_superuser
                }
            })

        except Exception as e:
            logger.error(f"GitHub Login Error: {e}")
            return Response({'error': str(e)}, status=500)


# =========================
# MICROSOFT OAUTH LOGIN
# =========================

class MicrosoftLoginView(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def microsoft_login(self, request):
        code = request.data.get('code')
        requested_role = (request.data.get('role') or 'USER').upper()

        if requested_role not in ['USER', 'INVESTIGATOR', 'ADMIN']:
            requested_role = 'USER'

        if not code:
            return Response({'error': 'Code is required.'}, status=400)

        try:
            # 1. Exchange code for access token
            token_response = requests.post(
                'https://login.microsoftonline.com/common/oauth2/v2.0/token',
                data={
                    'client_id': settings.MICROSOFT_CLIENT_ID,
                    'client_secret': settings.MICROSOFT_CLIENT_SECRET,
                    'code': code,
                    'redirect_uri': 'http://localhost:3000/auth/microsoft/callback',
                    'grant_type': 'authorization_code'
                }
            )
            token_data = token_response.json()
            access_token = token_data.get('access_token')

            if not access_token:
                logger.error(f"Microsoft Token Error: {token_data}")
                return Response({'error': 'Failed to obtain access token from Microsoft'}, status=400)

            # 2. Get user info
            user_response = requests.get(
                'https://graph.microsoft.com/v1.0/me',
                headers={'Authorization': f'Bearer {access_token}'}
            )
            user_data = user_response.json()
            
            email = user_data.get('mail') or user_data.get('userPrincipalName')
            
            if not email:
                return Response({'error': 'Could not retrieve email from Microsoft account'}, status=400)

            # 3. Create or get user
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email,
                    'first_name': user_data.get('givenName', ''),
                    'last_name': user_data.get('surname', ''),
                    'role': requested_role if requested_role in ['USER', 'INVESTIGATOR'] else 'USER'
                }
            )
            
            if not created and user.role != requested_role and not (user.is_staff or user.is_superuser):
                if requested_role in ['USER', 'INVESTIGATOR']:
                    user.role = requested_role
                    user.save(update_fields=['role'])

            role = getattr(user, 'role', 'USER').upper()
        
            # Update User Stats
            user.last_login = timezone.now()
            user.last_login_ip = get_client_ip(request)
            user.save(update_fields=['last_login', 'last_login_ip'])
            
            log_user_login(
                user,
                request,
                login_method='MICROSOFT',
                success=True,
                details={'new_user': created, 'role': role}
            )

            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'role': role,
                    'full_name': f"{user.first_name} {user.last_name}".strip(),
                    'is_admin': user.is_staff or user.is_superuser
                }
            })

        except Exception as e:
            logger.error(f"Microsoft Login Error: {e}")
            return Response({'error': str(e)}, status=500)



