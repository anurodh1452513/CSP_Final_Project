from django.contrib import admin
from .models import AuditLog, SecurityEvent


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """
    Admin interface for viewing audit logs.
    All fields are read-only to prevent tampering.
    """
    list_display = ('timestamp', 'action', 'user_email', 'user_role', 'ip_address', 'login_method', 'success_status')
    list_filter = ('action', 'timestamp', 'user__role')
    search_fields = ('user__email', 'user__username', 'ip_address', 'user_agent')
    readonly_fields = ('action', 'user', 'content_type', 'object_id', 'changes', 
                      'ip_address', 'user_agent', 'timestamp')
    ordering = ('-timestamp',)
    date_hierarchy = 'timestamp'
    
    # Pagination
    list_per_page = 50
    
    def user_email(self, obj):
        """Display user email"""
        return obj.user.email if obj.user else 'N/A'
    user_email.short_description = 'User Email'  # type: ignore[attr-defined]
    user_email.admin_order_field = 'user__email'  # type: ignore[attr-defined]
    
    def user_role(self, obj):
        """Display user role"""
        return obj.user.role if obj.user else 'N/A'
    user_role.short_description = 'Role'  # type: ignore[attr-defined]
    user_role.admin_order_field = 'user__role'  # type: ignore[attr-defined]
    
    def login_method(self, obj):
        """Extract login method from changes"""
        if obj.changes and isinstance(obj.changes, dict):
            return obj.changes.get('login_method', 'N/A')
        return 'N/A'
    login_method.short_description = 'Login Method'  # type: ignore[attr-defined]
    
    def success_status(self, obj):
        """Extract success status from changes"""
        if obj.changes and isinstance(obj.changes, dict):
            success = obj.changes.get('success', None)
            if success is True:
                return '✓ Success'
            elif success is False:
                return '✗ Failed/Pending'
        return 'N/A'
    success_status.short_description = 'Status'  # type: ignore[attr-defined]
    
    def has_add_permission(self, request):
        """Prevent manual creation of audit logs"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of audit logs"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Prevent modification of audit logs"""
        return False


@admin.register(SecurityEvent)
class SecurityEventAdmin(admin.ModelAdmin):
    """
    Admin interface for viewing security events.
    """
    list_display = ('timestamp', 'event_type', 'severity', 'user_email', 'ip_address', 'resolved', 'description_preview')
    list_filter = ('event_type', 'severity', 'resolved', 'timestamp')
    search_fields = ('description', 'user__email', 'ip_address')
    readonly_fields = ('event_type', 'severity', 'user', 'description', 'ip_address', 'timestamp')
    ordering = ('-timestamp',)
    date_hierarchy = 'timestamp'
    
    # Pagination
    list_per_page = 50
    
    # Allow marking as resolved
    fieldsets = (
        ('Event Information', {
            'fields': ('event_type', 'severity', 'timestamp')
        }),
        ('User & Location', {
            'fields': ('user', 'ip_address')
        }),
        ('Details', {
            'fields': ('description', 'resolved')
        }),
    )
    
    def user_email(self, obj):
        """Display user email"""
        return obj.user.email if obj.user else 'N/A'
    user_email.short_description = 'User Email'  # type: ignore[attr-defined]
    user_email.admin_order_field = 'user__email'  # type: ignore[attr-defined]
    
    def description_preview(self, obj):
        """Show truncated description"""
        if len(obj.description) > 100:
            return obj.description[:100] + '...'
        return obj.description
    description_preview.short_description = 'Description'  # type: ignore[attr-defined]
    
    def has_add_permission(self, request):
        """Prevent manual creation of security events"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Only superusers can delete security events"""
        return request.user.is_superuser



