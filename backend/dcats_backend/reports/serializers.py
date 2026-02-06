from rest_framework import serializers
from .models import Report


class ReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.ReadOnlyField(
        source='generated_by.username'
    )
    
    # Dynamic fields from linked Scan (Frontend expectation)
    name = serializers.SerializerMethodField()
    investigator = serializers.ReadOnlyField(source='generated_by.username')
    date = serializers.DateTimeField(source='created_at', format='%Y-%m-%d %H:%M')  # type: ignore[arg-type]
    metadata = serializers.SerializerMethodField()
    aiResults = serializers.SerializerMethodField()
    osint = serializers.SerializerMethodField()
    conclusions = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    tracing = serializers.SerializerMethodField()
    dossier = serializers.SerializerMethodField()
    result = serializers.ReadOnlyField(source='scan.result')
    scan_id = serializers.ReadOnlyField(source='scan.id')
    file_url = serializers.SerializerMethodField()
    file_type = serializers.ReadOnlyField(source='scan.file_type')

    class Meta:
        model = Report
        fields = '__all__'

    def get_name(self, obj):
        if obj.scan and obj.scan.scan_title:
            return obj.scan.scan_title
        return obj.scan.file_name if obj.scan else obj.title

    def get_metadata(self, obj):
        return obj.scan.scan_metadata if obj.scan else {}

    def get_aiResults(self, obj):
        if not obj.scan: return {}
        ai_tool_data = obj.scan.result.get('tool_ai_detection', {}).get('data', {})
        return {
            'score': obj.scan.ai_score,
            'indicators': obj.scan.manipulation_indicators,
            'ela_metrics': ai_tool_data.get('ela_metrics'),
            'external_data': ai_tool_data.get('external_data'),
            'contextual_assessment': obj.scan.result.get('contextual_assessment', {})
        }
    
    def get_osint(self, obj):
        # Already merged into scan_metadata in views.py, but could be specific here
        return obj.scan.scan_metadata.get('osint_forensics', {}) if obj.scan else {}

    def get_conclusions(self, obj):
        if not obj.scan: return obj.content
        name = obj.scan.scan_title or obj.scan.file_name
        return f"Forensic analysis of {name} identifies status as {obj.scan.status}. Confirmed via Neural Synthetic Analysis with {obj.scan.ai_score:.1f}% probability."

    def get_status(self, obj):
        return obj.scan.status if obj.scan else "FINAL"

    def get_tracing(self, obj):
        return obj.scan.source_attribution if obj.scan else {}

    def get_dossier(self, obj):
        if not obj.scan: return {}
        return obj.scan.result.get('dossier', {})

    def get_file_url(self, obj):
        if obj.scan and obj.scan.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.scan.file.url)
            return obj.scan.file.url
        return None



