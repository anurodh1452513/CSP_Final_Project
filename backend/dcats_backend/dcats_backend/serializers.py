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
    """
    Enhanced serializer including tutor's 6-scenario verdict framework data.
    """
    # Verdict engine fields (read-only, computed by backend)
    verdict = serializers.SerializerMethodField()
    color = serializers.SerializerMethodField()
    reason = serializers.SerializerMethodField()
    scenario = serializers.SerializerMethodField()
    confidence = serializers.SerializerMethodField()
    
    class Meta:
        model = Scan
        fields = '__all__'
    
    def get_verdict(self, obj):
        """Return tutor's verdict if available, else status"""
        return obj.tutor_verdict if obj.tutor_verdict else obj.status
    
    def get_color(self, obj):
        """Return tutor's color code"""
        return obj.tutor_color
    
    def get_reason(self, obj):
        """Return tutor's detailed reason"""
        return obj.tutor_reason or ""
    
    def get_scenario(self, obj):
        """Return which scenario was matched (A1-A4, R1-R2)"""
        return obj.tutor_scenario or ""
    
    def get_confidence(self, obj):
        """Return verdict confidence"""
        return obj.tutor_confidence

class ReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.ReadOnlyField(source='generated_by.username')

    class Meta:
        model = Report
        fields = '__all__'

class VerdictSerializer(serializers.Serializer):
    verdict = serializers.CharField()
    color = serializers.CharField()
    reason = serializers.CharField(required=False)

    def validate(self, data):
        verdict = data.get("verdict")
        color = data.get("color")

        # 🔴 HARD RULE: AI is always RED
        if verdict == "AI_GENERATED" and color != "red":
            raise serializers.ValidationError(
                "AI_GENERATED verdict must always be red"
            )

        # 🟢 HARD RULE: Only AUTHENTIC can be GREEN
        if color == "green" and verdict != "AUTHENTIC":
            raise serializers.ValidationError(
                "Green color is only allowed for AUTHENTIC verdict"
            )

        # ❌ Only binary verdicts allowed
        if verdict not in ("AI_GENERATED", "AUTHENTIC"):
            raise serializers.ValidationError(
                f"Invalid verdict '{verdict}'. Only AI_GENERATED or AUTHENTIC allowed."
            )

        return data




