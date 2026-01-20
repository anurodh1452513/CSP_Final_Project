from django.db import models
from django.conf import settings
import hashlib
import json

class Scan(models.Model):
    STATUS_CHOICES = [
        ('AUTHENTIC', 'Authentic'),
        ('SUSPICIOUS', 'Suspicious'),
        ('FAKE', 'Fake'),
        ('PENDING', 'Pending'),
    ]

    PLATFORM_CHOICES = [
        ('Instagram', 'Instagram'),
        ('Twitter', 'Twitter'),
        ('Facebook', 'Facebook'),
        ('TikTok', 'TikTok'),
        ('YouTube', 'YouTube'),
        ('Other', 'Other'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='scans')
    file = models.FileField(upload_to="scans/", null=True, blank=True)
    scan_title = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    file_type = models.CharField(max_length=50, db_index=True)
    source_platform = models.CharField(max_length=50, choices=PLATFORM_CHOICES, default='Other')
    scan_metadata = models.JSONField(default=dict, blank=True)
    ai_score = models.FloatField(default=0.0)
    manipulation_indicators = models.JSONField(default=list, blank=True)
    result = models.JSONField(default=dict, blank=True)
    source_attribution = models.JSONField(default=dict, blank=True)
    
    # Perceptual Hashes
    perceptual_hash_phash = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    perceptual_hash_dhash = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    perceptual_hash_ahash = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    
    # Sharer Identity
    sharer_name = models.CharField(max_length=255, blank=True, null=True, help_text="Name of the person who shared the content")
    sharer_location = models.CharField(max_length=255, blank=True, null=True, help_text="Reported physical location or address")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    scan_type = models.CharField(max_length=10, choices=[('file', 'File'), ('url', 'URL')], default='file', db_index=True)
    target_url = models.URLField(max_length=2000, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['created_at']),
        ]

    @property
    def file_name(self):
        if not self.file:
            return "network_resource"
        return self.file.name.split('/')[-1]

    def __str__(self):
        return f"Scan {self.id} - {self.status}"

class SystemLog(models.Model):
    LEVEL_CHOICES = [
        ('DEBUG', 'Debug'),
        ('INFO', 'Info'),
        ('WARNING', 'Warning'),
        ('ERROR', 'Error'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=255, db_index=True)
    details = models.TextField(null=True, blank=True)
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES, default='INFO', db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True, db_index=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    # Forensic Integrity (Hash Chain)
    previous_hash = models.CharField(max_length=64, null=True, blank=True)
    current_hash = models.CharField(max_length=64, null=True, blank=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['level', 'timestamp']),
        ]

    def save(self, *args, **kwargs):
        if not self.previous_hash:
            last_log = SystemLog.objects.order_by('-id').first()
            if last_log:
                self.previous_hash = last_log.current_hash
            else:
                self.previous_hash = "0" * 64
        
        # Generate current hash
        log_content = f"{self.action}{self.details}{self.timestamp}{self.previous_hash}"
        self.current_hash = hashlib.sha256(log_content.encode()).hexdigest()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.timestamp} - {self.action}"

class SystemSettings(models.Model):
    # Core Toggle
    enable_2fa = models.BooleanField(default=False)
    password_reset_90_days = models.BooleanField(default=True)
    session_timeout = models.BooleanField(default=True)
    
    # 2FA Enforcement
    enforce_2fa_user = models.BooleanField(default=False)
    enforce_2fa_investigator = models.BooleanField(default=False)
    ai_model_cache = models.BooleanField(default=True)
    db_optimization = models.BooleanField(default=True)
    api_rate_limiting = models.CharField(max_length=50, default="100 req/min")
    
    # API Integrations
    maltego_api = models.BooleanField(default=True)
    shodan_api = models.BooleanField(default=True)
    virustotal_api = models.BooleanField(default=True)
    exif_api = models.BooleanField(default=True)
    ai_api_enabled = models.BooleanField(default=False)
    
    # API Keys
    maltego_api_key = models.CharField(max_length=255, null=True, blank=True)
    shodan_api_key = models.CharField(max_length=255, null=True, blank=True)
    virustotal_api_key = models.CharField(max_length=255, null=True, blank=True)
    exif_api_key = models.CharField(max_length=255, null=True, blank=True)
    ai_api_key = models.CharField(max_length=255, null=True, blank=True)

    singleton_id = models.IntegerField(default=1, unique=True)

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(singleton_id=1)
        return obj

    def __str__(self):
        return "System Settings"
