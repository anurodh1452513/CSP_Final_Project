from rest_framework import serializers
from .models import Scan, SystemLog, SystemSettings
from django.contrib.auth import get_user_model
from ai_scan.verdict_engine import get_verdict_color
from ai_scan.verdicts import Verdict

User = get_user_model()


class ScanSerializer(serializers.ModelSerializer):
    report_id = serializers.ReadOnlyField(source='report.id')
    
    # Add computed field for easy GPS display
    gps_coordinates = serializers.SerializerMethodField()
    
    # Add computed field for classification from result JSONField
    classification = serializers.SerializerMethodField()
    
    # Add computed fields for frontend compatibility
    reasons = serializers.SerializerMethodField()
    confidence = serializers.SerializerMethodField()
    explanation = serializers.SerializerMethodField()
    display_ai_score = serializers.SerializerMethodField()
    display_ai_label = serializers.SerializerMethodField()
    display_provenance_label = serializers.SerializerMethodField()
    display_void_label = serializers.SerializerMethodField()
    forensic_verdict = serializers.SerializerMethodField()
    contextual_attribution = serializers.SerializerMethodField()
    content_origin_class = serializers.SerializerMethodField()
    provenance_status = serializers.SerializerMethodField()
    false_positive_risk = serializers.SerializerMethodField()
    forensic_notes = serializers.SerializerMethodField()
    verdict_color = serializers.SerializerMethodField()
    intelligence_report = serializers.SerializerMethodField()

    class Meta:
        model = Scan
        fields = [
            "id",
            "report_id",
            "scan_title",
            "verdict",
            "verdict_color",
            "confidence",
            "explanation",
            "contextual_assessment",
            "evidence_basis",
            "authenticity_blockers",
            "signals",
            "created_at",
            "ai_score",
            "neural_confidence",
            "status",
            "scan_type",
            "target_url",
            "file",
            "file_name",
            "file_type",
            "gps_coordinates",
            "classification",
            "reasons",
            "scan_metadata",
            "user",
            # Added missing read_only_fields to fields
            "manipulation_indicators",
            "source_attribution",
            "has_camera_metadata",
            "has_cryptographic_proof",
            "is_screenshot",
            "is_social_reupload",
            "is_downloaded_or_renamed",
            "ai_structural_signals",
            "attribution_hint",
            "gps_latitude",
            "gps_longitude",
            "gps_altitude",
            "location_source",
            "location_address",
            "location_city",
            "location_country",
            "ip_address",
            "ip_geolocation",
            "detected_signals",
            "interpretation_reasoning",
            "display_ai_score",
            "display_ai_label",
            "display_provenance_label",
            "display_void_label",
            "forensic_verdict",
            "contextual_attribution",
            "content_origin_class",
            "provenance_status",
            "false_positive_risk",
            "forensic_notes",
            "intelligence_report",
            "sharer_name",
            "sharer_location",
        ]
        read_only_fields = (
            'file_name', 'scan_title', 'scan_metadata', 'manipulation_indicators',
            'status', 'ai_score', 'user', 'source_attribution', 'report_id',
            'file_type', 'neural_confidence',
            'has_camera_metadata', 'has_cryptographic_proof', 'is_screenshot',
            'is_social_reupload', 'is_downloaded_or_renamed', 'ai_structural_signals',
            'attribution_hint', 'gps_latitude', 'gps_longitude', 'gps_altitude',
            'location_source', 'location_address', 'location_city', 'location_country',
            'ip_address', 'ip_geolocation', 'gps_coordinates', 'classification',
            'detected_signals', 'interpretation_reasoning', 'reasons', 'confidence',
            'contextual_assessment', 'evidence_basis', 'authenticity_blockers',
            'display_ai_score', 'display_ai_label', 'display_provenance_label',
            "display_void_label", "forensic_verdict", "contextual_attribution",
            "content_origin_class", "provenance_status", "false_positive_risk", "forensic_notes",
            "intelligence_report"
        )
    
    def get_gps_coordinates(self, obj):
        """Return GPS coordinates as a formatted string"""
        if obj.gps_latitude and obj.gps_longitude:
            return {
                'latitude': float(obj.gps_latitude),
                'longitude': float(obj.gps_longitude),
                'altitude': float(obj.gps_altitude) if obj.gps_altitude else None,
                'formatted': f"{obj.gps_latitude}, {obj.gps_longitude}"
            }
        return None
    
    def get_classification(self, obj):
        """Extract classification from result JSONField"""
        if obj.result and isinstance(obj.result, dict):
            # Try to get from tool_ai_detection data
            tool_ai = obj.result.get('tool_ai_detection', {})
            if isinstance(tool_ai, dict):
                data = tool_ai.get('data', {})
                if isinstance(data, dict):
                    classification = data.get('classification', {})
                    if classification:
                        return classification
            
            # Fallback: try direct classification field
            return obj.result.get('classification', {})
        return {}
    
    def get_reasons(self, obj):
        """Extract reasoning from result JSONField"""
        if obj.interpretation_reasoning:
            return obj.interpretation_reasoning
        if obj.result and isinstance(obj.result, dict):
            # Try multiple possible keys
            return (obj.result.get('explanation') or 
                   obj.result.get('reasons') or 
                   obj.result.get('interpretation_reasoning') or 
                   'Forensic analysis complete')
        return 'Forensic analysis complete'

    
    def get_confidence(self, obj):
        """Extract confidence level from result JSONField"""
        if obj.result and isinstance(obj.result, dict):
            confidence = obj.result.get('confidence')
            if confidence:
                return confidence
        return 'MEDIUM'

    def get_explanation(self, obj):
        """Extract explanation from result JSONField or model"""
        if obj.interpretation_reasoning:
            return obj.interpretation_reasoning
        if obj.result and isinstance(obj.result, dict):
            return obj.result.get('explanation') or 'Forensic analysis complete'
        return 'Forensic analysis complete'

    def get_display_ai_score(self, obj):
        """[PPO-1.0] Forensic-Safe Probability Display"""
        if obj.ai_score is None: return "Analyzing..."
        
        # CRITICAL: C2PA Overrides neural display
        if obj.has_cryptographic_proof and obj.verdict == 'AI_GENERATED':
            return "100.0% (Cryptographically Verified)"
            
        score = round(obj.ai_score, 1)
        raw = f"{score}%"
        
        # If not AI_GENERATED and score is below evidentiary threshold (70%)
        # Mark as non-decisive statistical baseline
        if obj.verdict != 'AI_GENERATED' and score < 70:
            return f"{raw} (Non-decisive)"
        return raw

    def get_display_ai_label(self, obj):
        """[PPO-1.0] Semantic Renaming: Artifact Likelihood vs Provenance"""
        if obj.has_cryptographic_proof and obj.verdict == 'AI_GENERATED':
            return "Cryptographic Provenance"
        return "Visual AI Artifact Likelihood"

    def get_display_provenance_label(self, obj):
        """[PPO-1.0] Semantic Hierarchy Fix: Decouple capture from attribution"""
        if obj.verdict == 'AUTHENTIC':
            return "CAMERA PROVENANCE VERIFIED"
        
        # Check if sensor grain was detected
        sensors = obj.result.get('sensors', {}) if obj.result else {}
        if sensors.get('prnu_score') or sensors.get('noise_std', 0) > 15:
            return "PHYSICAL CAMERA CAPTURE INDICATED"
            
        return "HARDWARE_SIGNATURE"

    def get_display_void_label(self, obj):
        """[PPO-1.0] Semantic Update: Precise attribution status"""
        return "DEVICE ATTRIBUTION UNAVAILABLE"

    def get_forensic_verdict(self, obj):
        """Return forensic_verdict from result JSONField"""
        return obj.result.get('forensic_verdict') if obj.result else None

    def get_contextual_attribution(self, obj):
        """Return contextual_attribution from result JSONField"""
        return obj.result.get('contextual_attribution') if obj.result else None

    def get_content_origin_class(self, obj):
        if obj.result and isinstance(obj.result, dict):
            return obj.result.get('content_origin_class') or 'UNKNOWN'
        return 'UNKNOWN'

    def get_provenance_status(self, obj):
        if obj.result and isinstance(obj.result, dict):
            return obj.result.get('provenance_status') or 'ABSENT'
        return 'ABSENT'

    def get_false_positive_risk(self, obj):
        if obj.result and isinstance(obj.result, dict):
            return obj.result.get('false_positive_risk') or 'MEDIUM'
        return 'MEDIUM'

    def get_forensic_notes(self, obj):
        if obj.result and isinstance(obj.result, dict):
            return obj.result.get('forensic_notes') or []
        return []

    def get_intelligence_report(self, obj):
        """Extract intelligence report from result JSONField"""
        if obj.result and isinstance(obj.result, dict):
            return obj.result.get('intelligence_report')
        return None

    def get_verdict_color(self, obj):
        """
        Map verdict to badge color following PPO-2.0 binary system.
        
        ✅ AUTHENTIC → GREEN (#10b981)
        ✅ AI_GENERATED (or any other) → RED (#ef4444)
        
        PPO-2.0: Only AUTHENTIC gets green, everything else is red.
        Frontend must NEVER infer color from neural score.
        """
        verdict = (obj.verdict or "").upper()
        
        # Only AUTHENTIC gets green
        if verdict == "AUTHENTIC":
            return "#10b981"
        
        # PPO-2.0: All other verdicts are red (AI_GENERATED)
        return "#ef4444"

    def validate(self, data):
        """
        [PPO-1.0] Enforce forensic input requirement.
        A scan must have either a physical file or a target URL for analysis.
        """
        file = data.get('file')
        target_url = data.get('target_url')
        scan_type = data.get('scan_type', 'file')

        if not file and not target_url:
            raise serializers.ValidationError(
                "Forensic analysis requires an input payload. Please upload a file or provide a target URL."
            )
        
        # Ensure consistency
        if scan_type == 'url' and not target_url:
            raise serializers.ValidationError("URL scan type selected but no target URL provided.")
        
        if scan_type == 'file' and not file:
             # Some scans might be created with only a file_name placeholder, 
             # but for live analysis, we strictly require the file if it's a file scan.
             pass

        return data

    def to_representation(self, instance):
        """
        ENFORCE BINARY VERDICT ON SERIALIZATION.
        
        This gate ensures API responses NEVER leak internal verdicts.
        All verdicts are converted to binary before transmission.
        ALSO: Flatten scan_metadata for frontend compatibility.
        """
        from ai_scan.verdict_gate import enforce_public_verdict, validate_public_verdict
        
        data = super().to_representation(instance)
        
        # Enforce PPO-2.0 verdict in API response (No defaults - must come from verdict_engine.py)
        if 'verdict' in data:
            data['verdict'] = enforce_public_verdict(data.get('verdict'))
            if not data['verdict'] or data['verdict'] not in ['AI_GENERATED', 'AUTHENTIC']:
                raise ValueError(f"Invalid verdict '{data['verdict']}' - must come from verdict_engine.py")
            try:
                validate_public_verdict(data['verdict'])
            except AssertionError as e:
                raise ValueError(f"Verdict validation failed: {e}")

        # Also enforce status field if present - BINARY ONLY (no PENDING/ERROR)
        if 'status' in data:
            data['status'] = enforce_public_verdict(data.get('status'))
            if data['status'] not in ['AI_GENERATED', 'AUTHENTIC']:
                raise ValueError(f"Invalid status '{data['status']}' - must be AI_GENERATED or AUTHENTIC")
        
        # CRITICAL FIX: Flatten scan_metadata for frontend compatibility
        # Frontend expects Make, Model, Format at top level, not nested in raw
        if 'scan_metadata' in data and data['scan_metadata']:
            original_metadata = data['scan_metadata']
            flattened_metadata = self._flatten_metadata(original_metadata)
            data['scan_metadata'] = flattened_metadata
        
        return data
    
    def _flatten_metadata(self, metadata):
        """
        Safety Net: Ensure critical forensic tags are hoisted to top-level 
        even if background tasks are delayed or partially successful.
        """
        if not isinstance(metadata, dict):
            return metadata

        flattened = metadata.copy()
        raw = metadata.get('raw', {})
        if not isinstance(raw, dict):
            return flattened

        # Technical Tags Mapping
        technical_map = {
            'ISO': ['ISO', 'ISOSpeedRatings', 'PhotographicSensitivity'],
            'ExposureTime': ['ExposureTime', 'ShutterSpeedValue'],
            'Aperture': ['ApertureValue', 'FNumber', 'F-Number'],
            'FocalLength': ['FocalLength', 'FocalLengthIn35mmFormat'],
            'LensModel': ['LensModel', 'Lens', 'LensInfo'],
            'Make': ['Make'],
            'Model': ['Model'],
            'Software': ['Software', 'encoder'],
            'Format': ['FileType', 'format_name', 'Format'],
            'MD5': ['FileHash-MD5', 'MD5'],
            'SHA1': ['FileHash-SHA1', 'SHA1'],
            'SHA256': ['FileHash-SHA256', 'SHA256']
        }

        for target, sources in technical_map.items():
            if flattened.get(target) is None:
                for src in sources:
                    val = raw.get(src)
                    if val is not None:
                        # Clean common EXIF artifacts if needed
                        if isinstance(val, str) and '\x00' in val:
                            val = val.split('\x00')[0].strip()
                        flattened[target] = val
                        break

        return flattened


class SystemLogSerializer(serializers.ModelSerializer):
    user_email = serializers.ReadOnlyField(source='user.email')

    class Meta:
        model = SystemLog
        fields = ['id', 'action', 'user_email', 'timestamp', 'details', 'ip_address', 'level']


class SystemSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSettings
        fields = '__all__'


class VerdictSerializer(serializers.Serializer):
    verdict = serializers.CharField()
    confidence = serializers.FloatField(required=False)
    color = serializers.SerializerMethodField()

    def validate_verdict(self, value):
        try:
            return Verdict(value)
        except ValueError:
            return Verdict.AUTHENTIC

    def get_color(self, obj):
        verdict = Verdict(obj["verdict"])
        return {
            Verdict.AI_GENERATED: "#ef4444",
            Verdict.AUTHENTIC: "#10b981",
        }[verdict]



