from rest_framework import serializers
from .models import AuditLog, SecurityEvent
from users.serializers import UserSerializer


class AuditLogSerializer(serializers.ModelSerializer):
    """
    Serializer for AuditLog model with user details.
    """
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_role = serializers.CharField(source='user.role', read_only=True)
    user_full_name = serializers.SerializerMethodField()
    login_method = serializers.SerializerMethodField()
    success_status = serializers.SerializerMethodField()
    
    class Meta:
        model = AuditLog
        fields = [
            'id',
            'action',
            'user',
            'user_email',
            'user_role',
            'user_full_name',
            'content_type',
            'object_id',
            'changes',
            'ip_address',
            'user_agent',
            'timestamp',
            'login_method',
            'success_status'
        ]
        read_only_fields = fields
    
    def get_user_full_name(self, obj):
        """Get user's full name"""
        if obj.user:
            return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username
        return 'N/A'
    
    def get_login_method(self, obj):
        """Extract login method from changes"""
        if obj.changes and isinstance(obj.changes, dict):
            return obj.changes.get('login_method', 'N/A')
        return 'N/A'
    
    def get_success_status(self, obj):
        """Extract success status from changes"""
        if obj.changes and isinstance(obj.changes, dict):
            success = obj.changes.get('success', None)
            if success is True:
                return 'SUCCESS'
            elif success is False:
                return 'FAILED'
        return 'UNKNOWN'


class SecurityEventSerializer(serializers.ModelSerializer):
    """
    Serializer for SecurityEvent model.
    """
    user_email = serializers.EmailField(source='user.email', read_only=True, allow_null=True)
    user_role = serializers.CharField(source='user.role', read_only=True, allow_null=True)
    
    class Meta:
        model = SecurityEvent
        fields = [
            'id',
            'event_type',
            'severity',
            'user',
            'user_email',
            'user_role',
            'description',
            'ip_address',
            'timestamp',
            'resolved'
        ]
        read_only_fields = [
            'id',
            'event_type',
            'severity',
            'user',
            'user_email',
            'user_role',
            'description',
            'ip_address',
            'timestamp'
        ]


class LoginLogSerializer(serializers.ModelSerializer):
    """
    Specialized serializer for login-specific audit logs.
    """
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_role = serializers.CharField(source='user.role', read_only=True)
    user_full_name = serializers.SerializerMethodField()
    login_method = serializers.SerializerMethodField()
    success = serializers.SerializerMethodField()
    additional_details = serializers.SerializerMethodField()
    
    class Meta:
        model = AuditLog
        fields = [
            'id',
            'user_email',
            'user_role',
            'user_full_name',
            'ip_address',
            'user_agent',
            'timestamp',
            'login_method',
            'success',
            'additional_details'
        ]
        read_only_fields = fields
    
    def get_user_full_name(self, obj):
        """Get user's full name"""
        if obj.user:
            return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username
        return 'N/A'
    
    def get_login_method(self, obj):
        """Extract login method from changes"""
        if obj.changes and isinstance(obj.changes, dict):
            return obj.changes.get('login_method', 'UNKNOWN')
        return 'UNKNOWN'
    
    def get_success(self, obj):
        """Extract success status from changes"""
        if obj.changes and isinstance(obj.changes, dict):
            return obj.changes.get('success', False)
        return False
    
    def get_additional_details(self, obj):
        """Get additional details excluding standard fields"""
        if obj.changes and isinstance(obj.changes, dict):
            # Return all details except the ones we've already extracted
            details = obj.changes.copy()
            details.pop('login_method', None)
            details.pop('success', None)
            details.pop('user_agent', None)
            return details
        return {}



