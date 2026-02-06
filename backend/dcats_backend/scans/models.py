from django.db import models
from django.conf import settings
import hashlib
import json

class Scan(models.Model):
    STATUS_CHOICES = [
        ('AUTHENTIC', 'Authentic'),
        ('AI_GENERATED', 'AI Generated'),
    ]

    ORIGIN_CHOICES = [
        ('AUTHENTIC', 'Authentic'),
        ('AI_GENERATED', 'AI Generated'),
    ]

    INTEGRITY_CHOICES = [
        ('AUTHENTIC', 'Authentic'),
        ('MANIPULATED', 'Manipulated'),
    ]

    PLATFORM_CHOICES = [
        ('Instagram', 'Instagram'),
        ('Twitter', 'Twitter'),
        ('Facebook', 'Facebook'),
        ('Messenger', 'Messenger'),
        ('TikTok', 'TikTok'),
        ('YouTube', 'YouTube'),
        ('Other', 'Other'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='scans')
    file = models.FileField(upload_to="scans/", null=True, blank=True)
    scan_title = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    file_type = models.CharField(max_length=50, db_index=True)
    source_platform = models.CharField(max_length=50, choices=PLATFORM_CHOICES, default='Other')
    ai_score = models.FloatField(default=0.0)
    neural_confidence = models.FloatField(default=0.0)
    
    detected_signals = models.JSONField(
        default=list,
        blank=True,
        help_text="List of forensic feature signals detected"
    )
    interpretation_reasoning = models.TextField(
        blank=True,
        null=True,
        help_text="Human-readable explanation of the interpretation"
    )
    
    # Granular Forensic Flags
    has_camera_metadata = models.BooleanField(default=False)
    has_cryptographic_proof = models.BooleanField(default=False)
    is_screenshot = models.BooleanField(default=False)
    is_social_reupload = models.BooleanField(default=False)
    is_downloaded_or_renamed = models.BooleanField(default=False)
    ai_structural_signals = models.BooleanField(default=False)
    attribution_hint = models.BooleanField(default=False)
    
    # Forensic Axes (SRS 2.1.2)
    origin_verdict = models.CharField(max_length=30, choices=ORIGIN_CHOICES, default='AUTHENTIC', db_index=True)
    origin_label = models.CharField(max_length=32, default='AUTHENTIC')  # Added back for DB compatibility
    verdict = models.CharField(max_length=32, default='AUTHENTIC')  # Added for DB compatibility
    integrity_status = models.CharField(max_length=20, choices=INTEGRITY_CHOICES, default='AUTHENTIC', db_index=True)
    
    # Detection confidence and interpretation  
    detection_confidence = models.CharField(
        max_length=30,
        default='MEDIUM',
        choices=[('HIGH', 'High'), ('MEDIUM', 'Medium'), ('LOW', 'Low')]
    )
    # Interpretation layer - NOT a verdict (verdicts are AI_GENERATED/AUTHENTIC only)
    feature_interpretation = models.CharField(
        max_length=30,
        default='AUTHENTIC',  # Binary system default
        choices=[('AUTHENTIC', 'Authentic'), ('AI_GENERATED', 'AI Generated')]
    )
    
    manipulation_indicators = models.JSONField(default=list, blank=True)
    ai_indicators = models.JSONField(default=list, blank=True)
    scan_metadata = models.JSONField(default=dict, blank=True)  # Added missing field
    result = models.JSONField(default=dict, blank=True)
    source_attribution = models.JSONField(default=dict, blank=True)
    
    # 🟢 PPO-1.0 Forensic Provenance (Formal fields)
    contextual_assessment = models.JSONField(default=dict, blank=True, help_text="Non-decisional explanation (e.g. laptop camera traits)")
    evidence_basis = models.JSONField(default=dict, blank=True, help_text="Signals detected vs absent")
    authenticity_blockers = models.JSONField(default=list, blank=True, help_text="Specific reasons why AUTHENTIC was blocked")
    signals = models.JSONField(default=dict, blank=True, help_text="Forensic artifact signals (e.g. noise, artifact scores)")
    
    # Perceptual Hashes
    perceptual_hash_phash = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    perceptual_hash_dhash = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    perceptual_hash_ahash = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    
    # 🔒 VERDICT LOCK SYSTEM (Perceptual Hash Identity Enforcement)
    verdict_locked = models.BooleanField(
        default=False,
        db_index=True,
        help_text="If True, verdict is permanently locked and cannot be recalculated. "
                  "Used when content identity is confirmed via perceptual hash match."
    )
    locked_reason = models.TextField(
        blank=True,
        null=True,
        help_text="Explanation for why verdict is locked (e.g., 'Hash match with scan #1234')"
    )
    matched_content_id = models.IntegerField(
        null=True,
        blank=True,
        db_index=True,
        help_text="ID of the original scan that this content matches via perceptual hash"
    )
    hash_match_confidence = models.CharField(
        max_length=20,
        choices=[('STRONG', 'Strong'), ('HIGH', 'High'), ('MEDIUM', 'Medium')],
        blank=True,
        null=True,
        help_text="Confidence level of perceptual hash match"
    )
    hash_distances = models.JSONField(
        default=dict,
        blank=True,
        help_text="Hamming distances for each hash type: {'phash': 3, 'ahash': 5, 'dhash': 4}"
    )
    
    # Sharer Identity
    sharer_name = models.CharField(max_length=255, blank=True, null=True, help_text="Name of the person who shared the content")
    sharer_location = models.CharField(max_length=255, blank=True, null=True, help_text="Reported physical location or address")
    
    # Enhanced Location Tracking (Comprehensive Geolocation)
    gps_latitude = models.DecimalField(max_digits=10, decimal_places=7, blank=True, null=True, help_text="GPS latitude from image EXIF or video metadata")
    gps_longitude = models.DecimalField(max_digits=10, decimal_places=7, blank=True, null=True, help_text="GPS longitude from image EXIF or video metadata")
    gps_altitude = models.DecimalField(max_digits=10, decimal_places=3, blank=True, null=True, help_text="GPS altitude in meters")
    location_source = models.CharField(max_length=50, blank=True, null=True, help_text="Source of location data: EXIF_GPS, IP_GEOLOCATION, METADATA, USER_PROVIDED")
    location_address = models.CharField(max_length=500, blank=True, null=True, help_text="Reverse-geocoded address or IP geolocation result")
    location_city = models.CharField(max_length=100, blank=True, null=True, help_text="City from geolocation")
    location_country = models.CharField(max_length=100, blank=True, null=True, help_text="Country from geolocation")
    ip_address = models.GenericIPAddressField(blank=True, null=True, help_text="IP address for URL scans or upload origin")
    ip_geolocation = models.JSONField(default=dict, blank=True, help_text="Full IP geolocation data from ipinfo.io or ip-api.com")
    
    # Phase 7: Chain of Custody (Hash-Chain Verification)
    custody_hash = models.CharField(max_length=64, blank=True, null=True, db_index=True, help_text="SHA-256 custody hash for this evidence")
    previous_custody_hash = models.CharField(max_length=64, blank=True, null=True, help_text="Hash of previous custody entry in chain")
    custody_timestamp = models.DateTimeField(blank=True, null=True, help_text="Timestamp when custody was established")
    custody_verified = models.BooleanField(default=False, help_text="Whether custody integrity has been verified")
    
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='AI_GENERATED', db_index=True)  # Error fallback
    scan_type = models.CharField(max_length=10, choices=[('file', 'File'), ('url', 'URL')], default='file', db_index=True)
    target_url = models.URLField(max_length=2000, null=True, blank=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True, help_text="Timestamp when scan was deleted")
    deleted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='deleted_scans', help_text="User who deleted the scan")
    deletion_reason = models.TextField(blank=True, null=True, help_text="Reason for deletion")
    is_archived = models.BooleanField(default=False, db_index=True)
    archived_at = models.DateTimeField(null=True, blank=True, help_text="Timestamp when scan was archived")
    
    # Content tracing and deletion history
    content_hash = models.CharField(max_length=64, blank=True, null=True, db_index=True, help_text="SHA-256 hash of original content for tracing")
    deletion_custody_hash = models.CharField(max_length=64, blank=True, null=True, help_text="Custody hash at time of deletion")
    trace_tokens = models.JSONField(default=list, blank=True, help_text="List of unique trace identifiers for recovery")
    
    # Lineage / Provenance Graph
    parent_scan = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='derived_scans', help_text="Original scan from which this one was derived or copied")
    
    # 🔴 TUTOR'S 6-SCENARIO VERDICT ENGINE INTEGRATION
    tutor_verdict = models.CharField(
        max_length=32, 
        choices=[
            ('AI_GENERATED', 'AI Generated'),
            ('AUTHENTIC', 'Authentic'),
        ],
        default='AUTHENTIC',
        db_index=True,
        help_text="Final verdict from tutor's 6-scenario framework"
    )
    tutor_color = models.CharField(
        max_length=10,
        choices=[('red', 'Red'), ('green', 'Green')],
        default='green',
        help_text="Color code: red=AI_GENERATED, green=AUTHENTIC (binary system only)"
    )
    tutor_reason = models.TextField(
        blank=True,
        null=True,
        help_text="Detailed explanation of verdict decision path"
    )
    tutor_scenario = models.CharField(
        max_length=10,
        choices=[
            ('A1', 'A1: C2PA Cryptographic Proof'),
            ('A2', 'A2: Known AI Platform'),
            ('A3', 'A3: Screenshot + Neural ≥90%'),
            ('A4', 'A4: Structural Impossibility'),
            ('R1', 'R1: Verified Real Camera'),
            ('R2', 'R2: Provenance Lost (Default)')
        ],
        blank=True,
        null=True,
        help_text="Which scenario was matched in the 6-scenario decision path"
    )
    tutor_confidence = models.FloatField(
        default=0.0,
        help_text="Confidence score (0-100) of the verdict"
    )
    
    # Forensic Markers for A4 & R1 Detection
    has_bayer_pattern = models.BooleanField(default=False, help_text="Bayer CFA pattern (camera indicator)")
    has_sensor_noise = models.BooleanField(default=False, help_text="Sensor noise (camera indicator)")
    has_camera_pipeline = models.BooleanField(default=False, help_text="Camera signal processing (camera indicator)")
    has_diffusion_artifacts = models.BooleanField(default=False, help_text="Diffusion model artifacts (AI indicator)")
    
    # Platform Detection for A2
    detected_ai_platform = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="AI platform detected (DALL-E, Gemini, Firefly, etc.)"
    )
    
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['created_at']),
        ]

    @property
    def file_name(self):
        """[PPO-1.0] Defensive naming: Prefer title, then file, then URL."""
        if self.scan_title:
            return self.scan_title
        if self.file:
            return self.file.name.split('/')[-1]
        if self.target_url:
            return self.target_url
        return "unlabeled_forensic_asset"

    def save(self, *args, **kwargs):
        """
        ENFORCE BINARY VERDICTS AT SAVE TIME.
        
        This is the gate between internal engine verdicts and database storage.
        Ensures verdict fields can ONLY contain: AI_GENERATED or AUTHENTIC
        """
        from ai_scan.verdict_gate import enforce_public_verdict, validate_public_verdict
        
        # Enforce binary verdicts on all verdict fields
        # If origin_verdict has internal value, convert it to binary
        if self.origin_verdict:
            self.origin_verdict = enforce_public_verdict(self.origin_verdict)
        else:
            raise ValueError("origin_verdict is required and must come from verdict_engine.py")
        
        # Sync status field with origin_verdict (for backward compatibility)
        if self.status:
            self.status = enforce_public_verdict(self.status)
        else:
            raise ValueError("status is required and must come from verdict_engine.py")
        
        # Sync verdict field
        if self.verdict:
            self.verdict = enforce_public_verdict(self.verdict)
        else:
            raise ValueError("verdict is required and must come from verdict_engine.py")
        
        # Defensive validation: ensure verdicts are correct
        try:
            validate_public_verdict(self.origin_verdict)
            validate_public_verdict(self.status)
            validate_public_verdict(self.verdict)
        except AssertionError as e:
            # Log the violation and raise error - no forcing defaults
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"VERDICT VIOLATION in Scan.save(): {e}")
            raise ValueError(f"Verdict validation failed: {e}. All verdicts must come from verdict_engine.py")
        
        super().save(*args, **kwargs)
        
        # Invalidate dashboard cache for this user
        try:
            from django.core.cache import cache
            cache_key = f"dashboard_stats_{self.user_id}"
            cache.delete(cache_key)
        except:
            pass

    def __str__(self):
        return f"Scan {getattr(self, 'id', 'N/A')} - {self.status}"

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
    ipinfo_api_key = models.CharField(max_length=255, null=True, blank=True, help_text='IPInfo.io API token for enhanced geolocation')

    singleton_id = models.IntegerField(default=1, unique=True)

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(singleton_id=1)
        return obj

    def __str__(self):
        return "System Settings"

class ScanDeletionLog(models.Model):
    """
    Immutable log of scan deletion events for content tracing and recovery.
    Maintains full chain of custody even after soft delete.
    """
    scan_id = models.IntegerField(db_index=True, help_text="Original scan ID (even if soft-deleted)")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='scan_deletions')
    content_hash = models.CharField(max_length=64, db_index=True, help_text="SHA-256 hash of deleted content")
    deletion_timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    deletion_reason = models.TextField(blank=True)
    custody_hash_before = models.CharField(max_length=64, help_text="Custody hash before deletion")
    custody_hash_after = models.CharField(max_length=64, help_text="Custody hash at deletion time")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    recoverable = models.BooleanField(default=True, help_text="Whether scan can be recovered from soft delete")
    recovery_token = models.CharField(max_length=64, unique=True, db_index=True, help_text="Token for recovery authorization")
    
    class Meta:
        ordering = ['-deletion_timestamp']
        indexes = [
            models.Index(fields=['scan_id', 'deletion_timestamp']),
            models.Index(fields=['content_hash', 'deletion_timestamp']),
            models.Index(fields=['user', 'deletion_timestamp']),
        ]
    
    def __str__(self):
        return f"Deletion of Scan {self.scan_id} on {self.deletion_timestamp}"


class ContentTraceLog(models.Model):
    """
    Track all content movements, copies, and transformations for forensic tracing.
    Allows recovery of content lineage and all derivatives.
    """
    original_scan_id = models.IntegerField(db_index=True, help_text="ID of original scanned content")
    derived_scan_id = models.IntegerField(null=True, blank=True, db_index=True, help_text="ID if content was copied/derived")
    content_hash = models.CharField(max_length=64, db_index=True, help_text="Hash of content being traced")
    action = models.CharField(
        max_length=50,
        choices=[
            ('CREATED', 'Original scan created'),
            ('COPIED', 'Content copied to new scan'),
            ('MODIFIED', 'Content modified'),
            ('DELETED', 'Content marked for deletion'),
            ('RECOVERED', 'Deleted content recovered'),
            ('EXPORTED', 'Content exported'),
            ('SHARED', 'Content shared with user'),
        ],
        db_index=True
    )
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='content_traces')
    details = models.JSONField(default=dict, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    trace_chain = models.TextField(blank=True, help_text="Full lineage path as colon-separated IDs")
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Content Trace Log"
        verbose_name_plural = "Content Trace Logs"
        indexes = [
            models.Index(fields=['original_scan_id', 'timestamp']),
            models.Index(fields=['content_hash', 'action']),
            models.Index(fields=['actor', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.action} - Scan {self.original_scan_id} at {self.timestamp}"


class ForensicEvent(models.Model):
    """Immutable record of a forensic analysis step (SRS 2.1.3 compliant)"""
    scan = models.ForeignKey(Scan, on_delete=models.CASCADE, related_name='events')
    event_type = models.CharField(max_length=64, db_index=True)
    details = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = "Forensic Event"
        verbose_name_plural = "Forensic Events"

    def __str__(self):
        return f"{self.event_type} - Scan {getattr(self, 'scan_id', 'N/A')}"

class VerdictOverride(models.Model):
    """Authorized manual override of a neural forensic verdict (Audit Layer)"""
    scan = models.OneToOneField(Scan, on_delete=models.CASCADE, related_name='override')
    overridden_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    previous_verdict = models.CharField(max_length=32)
    new_verdict = models.CharField(max_length=32)
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "Verdict Override"
        verbose_name_plural = "Verdict Overrides"

    def __str__(self):
        return f"Override for Scan {getattr(self, 'scan_id', 'N/A')}"



