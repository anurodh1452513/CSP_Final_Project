from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class OSINTLookup(models.Model):
    """Model for storing OSINT lookup results"""

    LOOKUP_TYPES = [
        ('WHOIS', 'WHOIS Lookup'),
        ('DNS', 'DNS Resolution'),
        ('SSL', 'SSL Certificate Analysis'),
        ('HEADERS', 'HTTP Headers Analysis'),
        ('IP_INFO', 'IP Information'),
        ('DOMAIN_INFO', 'Domain Information'),
        ('EMAIL_VERIFICATION', 'Email Verification'),
        ('PHONE_LOOKUP', 'Phone Number Lookup'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('TIMEOUT', 'Timeout'),
    ]

    id = models.AutoField(primary_key=True)
    lookup_type = models.CharField(max_length=20, choices=LOOKUP_TYPES)
    target = models.CharField(max_length=500)  # Domain, IP, email, phone, etc.
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    results = models.JSONField(null=True, blank=True)  # Store lookup results
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)
    requested_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='osint_lookups')

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['lookup_type', 'status']),
            models.Index(fields=['target']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.lookup_type} - {self.target}"

    def mark_completed(self, results=None, error=None):
        """Mark the lookup as completed"""
        self.status = 'FAILED' if error else 'COMPLETED'
        self.results = results
        self.error_message = error
        self.completed_at = timezone.now()
        self.save()

class OSINTIntel(models.Model):
    """Model for storing OSINT intelligence data"""

    SEVERITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]

    CONFIDENCE_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    ]

    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=500)
    description = models.TextField()
    source = models.CharField(max_length=200)  # Source of intelligence (VirusTotal, Shodan, etc.)
    source_url = models.URLField(null=True, blank=True)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default='MEDIUM')
    confidence = models.CharField(max_length=10, choices=CONFIDENCE_CHOICES, default='MEDIUM')
    indicators = models.JSONField(null=True, blank=True)  # IOCs, hashes, domains, etc.
    raw_data = models.JSONField(null=True, blank=True)  # Raw response from source
    tags = models.JSONField(default=list)  # Tags for categorization
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='osint_intel')

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['severity', 'is_active']),
            models.Index(fields=['source']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.severity} - {self.title}"

class OSINTSource(models.Model):
    """Model for managing OSINT data sources"""

    SOURCE_TYPES = [
        ('API', 'API Endpoint'),
        ('FEED', 'Data Feed'),
        ('SCRAPER', 'Web Scraper'),
        ('MANUAL', 'Manual Entry'),
    ]

    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('ERROR', 'Error'),
        ('MAINTENANCE', 'Maintenance'),
    ]

    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200, unique=True)
    source_type = models.CharField(max_length=10, choices=SOURCE_TYPES)
    description = models.TextField(null=True, blank=True)
    base_url = models.URLField(null=True, blank=True)
    api_key = models.CharField(max_length=500, null=True, blank=True)  # Encrypted in production
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='ACTIVE')
    last_successful_fetch = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(null=True, blank=True)
    fetch_interval = models.PositiveIntegerField(default=3600)  # seconds
    is_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.source_type})"

class OSINTAlert(models.Model):
    """Model for OSINT-based alerts and notifications"""

    ALERT_TYPES = [
        ('MALWARE', 'Malware Detection'),
        ('PHISHING', 'Phishing Campaign'),
        ('DATA_BREACH', 'Data Breach'),
        ('INFRASTRUCTURE', 'Infrastructure Change'),
        ('DOMAIN', 'Domain Activity'),
        ('IP', 'IP Activity'),
        ('EMAIL', 'Email Activity'),
    ]

    STATUS_CHOICES = [
        ('NEW', 'New'),
        ('INVESTIGATING', 'Investigating'),
        ('RESOLVED', 'Resolved'),
        ('FALSE_POSITIVE', 'False Positive'),
    ]

    id = models.AutoField(primary_key=True)
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    title = models.CharField(max_length=500)
    description = models.TextField()
    severity = models.CharField(max_length=10, choices=OSINTIntel.SEVERITY_CHOICES, default='MEDIUM')
    indicators = models.JSONField(null=True, blank=True)
    source_intel = models.ForeignKey(OSINTIntel, on_delete=models.CASCADE, related_name='alerts')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='NEW')
    assigned_to = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='assigned_alerts')
    case = models.ForeignKey('cases.Case', null=True, blank=True, on_delete=models.SET_NULL, related_name='osint_alerts')
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['alert_type', 'status']),
            models.Index(fields=['severity', 'status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.alert_type} - {self.title}"

    def resolve(self, user, notes=None):
        """Mark alert as resolved"""
        self.status = 'RESOLVED'
        self.resolved_at = timezone.now()
        if notes:
            self.notes = notes
        self.save()



