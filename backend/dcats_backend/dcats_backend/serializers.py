from rest_framework import serializers
from django.contrib.auth import get_user_model
from cases.models import Case
from scans.models import Scan
from reports.models import Report

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'password')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

class CaseSerializer(serializers.ModelSerializer):
    investigator_name = serializers.ReadOnlyField(source='investigator.username')

    class Meta:
        model = Case
        fields = '__all__'

class ScanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Scan
        fields = '__all__'

class ReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.ReadOnlyField(source='generated_by.username')

    class Meta:
        model = Report
        fields = '__all__'
