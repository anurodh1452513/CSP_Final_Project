import pyotp
import qrcode
import io
import base64
from django.conf import settings
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import User
from .serializers import UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return super().get_permissions()

    def update(self, request, *args, **kwargs):
        return self._update_user(request, partial=False, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        return self._update_user(request, partial=True, *args, **kwargs)

    def _update_user(self, request, partial=False, *args, **kwargs):
        user = self.get_object()
        # Admin can update anyone; Users can only update themselves (enforced by permissions/logic if needed)
        # Assuming permissions are already handled or standard IsAuthenticated is enough for now.
        
        serializer = self.get_serializer(user, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        
        # Check for password field
        if 'password' in request.data:
            user.set_password(request.data['password'])
            # Don't save password via serializer.save() to avoid double-hashing issues or plaintext
            # Remove password from validated_data if relying on serializer.save(), 
            # but standard serializer.save() usually handles password if using create_user.
            # Here for update, manual set_password is safer.
            
            # Remove password from data to let serializer handle other fields
            # or save user first then let serializer save others.
            
            # Simpler approach:
            self.perform_update(serializer)
            user.set_password(request.data['password'])
            user.save()
        else:
            self.perform_update(serializer)

        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['post'], url_path='setup-2fa')
    def setup_2fa(self, request):
        """Generates a TOTP secret and returns a QR code (base64)"""
        user = request.user
        user_role = getattr(user, 'role', 'USER').upper()
        if user_role != 'ADMIN' and not (user.is_superuser or user.is_staff):
            return Response({'error': '2FA setup is restricted to admin users.'}, status=status.HTTP_403_FORBIDDEN)
        if user.two_factor_enabled:
            return Response({'error': '2FA is already enabled'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Generate secret if not exists
        if not user.two_factor_secret:
            user.two_factor_secret = pyotp.random_base32()
            user.save()
            
        totp = pyotp.TOTP(user.two_factor_secret)
        provisioning_url = totp.provisioning_uri(name=user.email, issuer_name="DCATS Intel")
        
        # Generate QR Code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(provisioning_url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        qr_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        return Response({
            'secret': user.two_factor_secret,
            'qr_code': f"data:image/png;base64,{qr_base64}"
        })

    @action(detail=False, methods=['post'], url_path='verify-2fa')
    def verify_2fa(self, request):
        """Verifies the 6-digit code and enables 2FA for the user"""
        user = request.user
        user_role = getattr(user, 'role', 'USER').upper()
        if user_role != 'ADMIN' and not (user.is_superuser or user.is_staff):
            return Response({'error': '2FA verification is restricted to admin users.'}, status=status.HTTP_403_FORBIDDEN)
        code = request.data.get('code')
        
        if not code:
            return Response({'error': 'Code required'}, status=status.HTTP_400_BAD_REQUEST)
            
        # TOTP for admin
        if not user.two_factor_secret:
            return Response({'error': '2FA setup not initiated'}, status=status.HTTP_400_BAD_REQUEST)
            
        totp = pyotp.TOTP(user.two_factor_secret)
        if totp.verify(code):
            user.two_factor_enabled = True
            user.save()
            return Response({'message': '2FA enabled successfully!'})
        else:
            return Response({'error': 'Invalid code. Verification failed.'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='disable-2fa')
    def disable_2fa(self, request):
        """Disables 2FA for the user"""
        user = request.user
        user_role = getattr(user, 'role', 'USER').upper()
        if user_role != 'ADMIN' and not (user.is_superuser or user.is_staff):
            return Response({'error': '2FA disable is restricted to admin users.'}, status=status.HTTP_403_FORBIDDEN)
        user.two_factor_enabled = False
        user.two_factor_secret = None
        user.save()
        return Response({'message': '2FA disabled successfully.'})


class GoogleLoginView(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'], url_path='')
    def google_login(self, request):
        token = request.data.get('token')
        requested_role = request.data.get('role', 'USER')
        requested_role = requested_role.upper()
        if requested_role not in ['USER', 'INVESTIGATOR', 'ADMIN']:
            requested_role = 'USER'
        if not token:
            return Response({'error': 'Token is required'}, status=status.HTTP_400_BAD_REQUEST)

        if not getattr(settings, 'GOOGLE_CLIENT_ID', None) or settings.GOOGLE_CLIENT_ID.startswith('YOUR_'):
            return Response({'error': 'Google OAuth is not configured on the backend (set GOOGLE_CLIENT_ID).'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        try:
            # Verify the Google ID token
            idinfo = id_token.verify_oauth2_token(token, google_requests.Request(), settings.GOOGLE_CLIENT_ID)

            if idinfo['iss'] not in ['accounts.google.com', 'https://accounts.google.com']:
                raise ValueError('Wrong issuer.')

            # Get user info from token
            email = idinfo['email']
            first_name = idinfo.get('given_name', '')
            last_name = idinfo.get('family_name', '')

            # Find or create the user
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email,
                    'first_name': first_name,
                    'last_name': last_name,
                    'role': requested_role
                }
            )

            if not created and requested_role in ['USER', 'INVESTIGATOR']:
                current_role = getattr(user, 'role', 'USER').upper()
                if current_role != requested_role:
                    user.role = requested_role
                    user.save(update_fields=['role'])

            # Global 2FA Enforcement for non-admin roles
            user_role = getattr(user, 'role', 'USER').upper()
            is_2fa_mandatory = user_role in ['USER', 'INVESTIGATOR']

            if is_2fa_mandatory or user.two_factor_enabled:
                # Use Email OTP for mandatory roles
                if is_2fa_mandatory:
                    from .utils import send_email_otp
                    send_email_otp(user)
                    message = 'A verification code has been sent to your email.'
                else:
                    # Fallback for old TOTP users (like Admin if not mandatory)
                    if not user.two_factor_secret:
                        user.two_factor_secret = pyotp.random_base32()
                        user.two_factor_enabled = True
                        user.save(update_fields=['two_factor_secret', 'two_factor_enabled'])
                    message = 'Two-factor authentication required.'

                response_data = {
                    'two_factor_required': True,
                    'email': user.email,
                    'message': message,
                    'is_email_otp': is_2fa_mandatory 
                }
                
                # [DEV ONLY] Expose OTP
                if settings.DEBUG and is_2fa_mandatory:
                    response_data['debug_otp'] = user.email_otp

                return Response(response_data, status=status.HTTP_200_OK)

            # Log successful Google OAuth login
            from logs.utils import log_user_login
            log_user_login(user, request, login_method='GOOGLE', success=True, 
                          details={'role': user_role, 'new_user': created})

            # Generate tokens
            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'role': getattr(user, 'role', 'USER').upper(),
                    'full_name': f"{user.first_name} {user.last_name}".strip()
                }
            })

        except ValueError as e:
            # Log failed Google login attempt
            from logs.utils import log_failed_login
            token_preview = str(token)[:20] + '...' if token and len(str(token)) > 20 else str(token)
            log_failed_login(f"Google Token: {token_preview}", request, 
                           reason=f'Invalid token: {str(e)}', login_method='GOOGLE')
            return Response({'error': f'Invalid token: {str(e)}'}, status=status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            # Log unexpected error
            from logs.utils import log_failed_login
            log_failed_login("Google OAuth", request, 
                           reason=f'Server error: {str(e)}', login_method='GOOGLE')
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
