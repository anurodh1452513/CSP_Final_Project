import random
import string
import logging
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta

logger = logging.getLogger(__name__)

def generate_otp(length=6):
    """Generate a numeric OTP of given length."""
    return ''.join(random.choices(string.digits, k=length))

def send_email_otp(user):
    """
    Generates an OTP, saves it to the user instance, and sends it via email.
    Uses threading to prevent blocking the main request cycle.
    """
    otp = generate_otp()
    # Set expiration time (e.g., 10 minutes from now)
    expires_at = timezone.now() + timedelta(minutes=10)
    
    user.email_otp = otp
    user.email_otp_expires_at = expires_at
    user.save(update_fields=['email_otp', 'email_otp_expires_at'])
    
    subject = 'Your DCATS Verification Code'
    message = f'Hello {user.first_name},\n\nYour verification code is: {otp}\n\nThis code expires in 10 minutes.\n\nRegards,\nDCATS Security Team'
    from_email = settings.EMAIL_HOST_USER or 'noreply@dcats.com'
    recipient_list = [user.email]
    
    import threading

    def send_mail_async(subject, message, from_email, recipient_list):
        try:
            send_mail(subject, message, from_email, recipient_list)
            logger.info(f"OTP sent to {recipient_list}: {otp}")
        except Exception as e:
            logger.error(f"Error sending async email: {e}")

    thread = threading.Thread(target=send_mail_async, args=(subject, message, from_email, recipient_list))
    thread.start()
    
    return True

def verify_email_otp(user, otp):
    """
    Verifies the provided OTP against the stored one.
    """
    if not user.email_otp or not user.email_otp_expires_at:
        return False
        
    if timezone.now() > user.email_otp_expires_at:
        return False
        
    if user.email_otp == otp:
        # Clear the OTP after successful verification to prevent reuse
        user.email_otp = None
        user.email_otp_expires_at = None
        user.save(update_fields=['email_otp', 'email_otp_expires_at'])
        return True
        
    return False

import qrcode
import io
import base64
import pyotp

def generate_qr_code(user):
    """
    Generates a TOTP secret (if missing) and returns a QR code (base64) for the user.
    """
    if not user.two_factor_secret:
        user.two_factor_secret = pyotp.random_base32()
        user.save(update_fields=['two_factor_secret'])
        
    totp = pyotp.TOTP(user.two_factor_secret)
    provisioning_url = totp.provisioning_uri(name=user.email, issuer_name="DCATS Intel")
    
    # Generate QR Code
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(provisioning_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")  # type: ignore[call-arg]
    qr_base64 = base64.b64encode(buffered.getvalue()).decode()
    
    return f"data:image/png;base64,{qr_base64}"



