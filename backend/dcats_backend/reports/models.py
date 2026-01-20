from django.db import models
from django.conf import settings


class Report(models.Model):
    title = models.CharField(max_length=200)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    scan = models.OneToOneField('scans.Scan', on_delete=models.CASCADE, null=True, blank=True, related_name='report')
    content = models.TextField()  # JSON or HTML content summary
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
