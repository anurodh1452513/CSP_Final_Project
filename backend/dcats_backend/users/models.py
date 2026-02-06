from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('INVESTIGATOR', 'Investigator'),
        ('USER', 'User'),
    )
    email = models.EmailField(unique=True, null=False, blank=False)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='USER')
    
    # 2FA and Security
    two_factor_enabled = models.BooleanField(default=False)
    two_factor_secret = models.CharField(max_length=32, blank=True, null=True)
    email_otp = models.CharField(max_length=6, blank=True, null=True)
    email_otp_expires_at = models.DateTimeField(blank=True, null=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    is_locked = models.BooleanField(default=False)
    
    # Phase 7: 2FA Enforcement Hardening
    two_factor_grace_logins = models.IntegerField(default=3, help_text="Remaining grace logins before 2FA is mandatory")
    two_factor_setup_required = models.BooleanField(default=False, help_text="Whether user must setup 2FA")
    two_factor_last_prompted = models.DateTimeField(blank=True, null=True, help_text="Last time user was prompted to setup 2FA")

    class Meta:
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.username} ({self.role})"



