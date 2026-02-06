from django.db import models
from django.conf import settings
from django.utils import timezone

class Case(models.Model):
    STATUS_CHOICES = (
        ('OPEN', 'Open'),
        ('IN_PROGRESS', 'In Progress'),
        ('CLOSED', 'Closed'),
        ('ARCHIVED', 'Archived'),
    )
    
    PRIORITY_CHOICES = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    )
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN', db_index=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM', db_index=True)
    linked_scans = models.ManyToManyField('scans.Scan', related_name='associated_cases', blank=True)
    investigator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='assigned_cases', db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    is_deleted = models.BooleanField(default=False)  # Soft delete

    class Meta:
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['investigator', 'status']),
            models.Index(fields=['priority', 'status']),
        ]
        ordering = ['-priority', '-created_at']

    def __str__(self):
        return self.title
    
    def soft_delete(self):
        """Soft delete - mark as deleted without removing from database"""
        self.is_deleted = True
        self.save()
    
    def archive(self):
        """Archive case"""
        self.status = 'ARCHIVED'
        self.archived_at = timezone.now()
        self.save()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Invalidate dashboard cache for this investigator
        if self.investigator_id:
            try:
                from django.core.cache import cache
                cache_key = f"dashboard_stats_{self.investigator_id}"
                cache.delete(cache_key)
            except:
                pass

class CaseNote(models.Model):
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='notes')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['case', 'created_at']),
            models.Index(fields=['author']),
        ]

    def __str__(self):
        return f"Note on {self.case.title} by {self.author.email if self.author else 'External'}"



