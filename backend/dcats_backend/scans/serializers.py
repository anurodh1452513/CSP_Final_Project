from rest_framework import serializers
from .models import Scan, SystemLog, SystemSettings
from django.contrib.auth import get_user_model

User = get_user_model()


class ScanSerializer(serializers.ModelSerializer):
    report_id = serializers.ReadOnlyField(source='report.id')

    class Meta:
        model = Scan
        fields = '__all__'
        read_only_fields = (
            'file_name', 'scan_metadata', 'manipulation_indicators',
            'status', 'ai_score', 'user', 'source_attribution', 'report_id'
        )


class SystemLogSerializer(serializers.ModelSerializer):
    user_email = serializers.ReadOnlyField(source='user.email')

    class Meta:
        model = SystemLog
        fields = ['id', 'action', 'user_email', 'timestamp', 'details', 'ip_address', 'level']


class SystemSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSettings
        fields = '__all__'
