from rest_framework import serializers
from .models import Case, CaseNote
from scans.models import Scan

class LinkedScanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Scan
        fields = ['id', 'scan_title', 'status', 'ai_score', 'scan_metadata', 'source_platform', 'created_at']


class CaseNoteSerializer(serializers.ModelSerializer):
    author_name = serializers.ReadOnlyField(source='author.email')

    class Meta:
        model = CaseNote
        fields = ['id', 'case', 'author', 'author_name', 'content', 'created_at']
        read_only_fields = ['case', 'author']

class CaseSerializer(serializers.ModelSerializer):
    investigator_name = serializers.ReadOnlyField(source='investigator.email')
    notes = CaseNoteSerializer(many=True, read_only=True)
    linked_scans_data = LinkedScanSerializer(source='linked_scans', many=True, read_only=True)

    class Meta:
        model = Case
        fields = [
            'id', 'title', 'description', 'status', 'priority', 
            'investigator', 'investigator_name', 'notes', 
            'linked_scans', 'linked_scans_data',
            'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'linked_scans': {'write_only': True}
        }



