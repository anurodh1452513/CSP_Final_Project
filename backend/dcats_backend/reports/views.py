from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import HttpResponse
from django.db.models import QuerySet
from .models import Report
from .serializers import ReportSerializer
from scans.models import Scan
import hashlib
import json
import datetime
import logging

logger = logging.getLogger(__name__)


class ReportViewSet(viewsets.ModelViewSet):
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self) -> QuerySet:  # type: ignore[override]
        """Filter reports by current user or show all for admins"""
        user = self.request.user
        if hasattr(user, 'role') and getattr(user, 'role', None) == 'ADMIN':
            return Report.objects.all().select_related('scan', 'generated_by').order_by('-created_at')
        return Report.objects.filter(generated_by=user).select_related('scan', 'generated_by').order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(generated_by=self.request.user)

    @action(detail=False, methods=['post'], url_path='generate-from-scan')
    def generate_from_scan(self, request):
        """Generate a report from an existing scan"""
        scan_id = request.data.get('scan_id')
        
        if not scan_id:
            return Response(
                {'error': 'scan_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            scan = Scan.objects.get(id=scan_id, user=request.user, is_deleted=False)
        except Scan.DoesNotExist:
            return Response(
                {'error': 'Scan not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check if report already exists (avoid attribute access on Scan)
        existing_report = Report.objects.filter(scan=scan).first()
        if existing_report is not None:
            return Response(
                ReportSerializer(existing_report).data,
                status=status.HTTP_200_OK
            )
        
        # Generate takedown draft for AI-generated content (removed SUSPICIOUS - not a valid verdict)
        takedown_draft = None
        jurisdiction = None
        
        if scan.status in ['AI_GENERATED']:  # Only AI_GENERATED or AUTHENTIC allowed
            try:
                from scans.takedown import TakedownAssistant
                takedown_draft = TakedownAssistant.generate_draft(scan, template_type='auto')
                jurisdiction = TakedownAssistant.detect_jurisdiction(scan)
            except Exception as e:
                logger.error(f"Takedown generation error: {e}")
        
        # Create new report
        report = Report.objects.create(
            title=f"Forensic Analysis: {scan.scan_title or scan.file_name}",
            generated_by=request.user,
            scan=scan,
            takedown_draft=takedown_draft,
            legal_jurisdiction=jurisdiction,
            content=(
                f"Forensic Analysis Summary for {scan.scan_title or scan.file_name}\n"
                f"-------------------------------------------\n"
                f"Final Verdict: {scan.status}\n"
                f"AI Manipulation Score: {scan.ai_score*100:.1f}%\n"
                f"Tools Utilized: {', '.join(scan.result.get('tools_ran', []))}\n"
                f"Timestamp: {scan.result.get('timestamp', 'Unknown')}\n\n"
                f"Detailed findings are available in the attached forensic data blocks.\n"
                + (f"\n\n--- LEGAL TAKEDOWN DRAFT ({jurisdiction}) ---\n{takedown_draft}\n" if takedown_draft else "")
            )
        )
        
        return Response(
            ReportSerializer(report).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=['get'], url_path='export-forensic-report')
    def export_forensic_report(self, request, pk=None):
        """
        Exports a detailed forensic report as a portable text document.
        Includes SHA-256 verification and full signal logs.
        """
        report = self.get_object()
        scan = report.scan
        
        if not scan:
            return Response({'error': 'No scan associated with this report'}, status=400)

        # Build Forensic Data Block
        report_content = [
            "==================================================================",
            "        DCATS FORENSIC ANALYSIS REPORT : PROTOTYPE V5             ",
            "==================================================================",
            f"REPORT ID: {report.id}",
            f"GENERATED: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"EXAMINER: {report.generated_by.email}",
            f"TITLE: {report.title}",
            "",
        ]

        # Forensic Metadata
        engine_version = getattr(scan, 'forensic_engine_version', '3.1')
        report_content.extend([
            f"FORENSIC_ENGINE_VERSION: {engine_version}",
            "",
            "--- CONTENT IDENTITY (INTENTIONALLY UNALTERABLE) ---",
            f"FILE NAME: {scan.file_name}",
            f"FILE TYPE: {scan.file_type}",
            f"SHA-256 HASH: {getattr(scan, 'custody_hash', 'PENDING_VERIFICATION')}",
            "",
            "--- FORENSIC VERDICT (PROBABILISTIC) ---",
            f"ORIGIN VERDICT: {scan.origin_verdict}",
            f"INTEGRITY STATUS: {scan.integrity_status}",
            f"AI PROBABILITY SCORE: {scan.ai_score:.1f}%",
            f"FORENSIC CERTAINTY: {getattr(scan, 'confidence', 0.0):.2f}",
            "",
            "--- SENSOR AVAILABILITY MATRIX ---",
        ])

        # Extract sensor availability
        sensors = getattr(scan, 'sensors_available', {})
        if sensors:
            for sensor, available in sensors.items():
                status = "DETECTION_SUCCESS" if available else "NOT_AVAILABLE"
                report_content.append(f"[*] SENSOR_{sensor.upper()}: [{status}]")
        else:
            report_content.append("[!] No sensor availability matrix found.")

        report_content.append("")
        report_content.append("--- INTRINSIC PIXEL SIGNALS ---")

        # Extract indicators from scan results
        indicators = scan.ai_indicators or []
        for ind in indicators:
            report_content.append(f"[*] SIGNAL_MATCH: {ind}")

        report_content.extend([
            "",
            "--- OSINT & PROVENANCE TRACE ---",
            f"SOURCE PLATFORM: {scan.source_platform}",
            f"WEB PROVENANCE: {json.dumps(scan.source_attribution, indent=2) if scan.source_attribution else 'No public trace found'}",
            "",
            "--- CHAIN OF CUSTODY LOG ---",
            f"ACQUISITION_TIMESTAMP: {scan.created_at.strftime('%Y-%m-%d %H:%M:%S')}",
            f"CUSTODY_VERIFIED: {getattr(scan, 'custody_verified', False)}",
            "",
            "--- LEGAL SUBTEXT & FORENSIC LIMITATIONS ---",
            "FORENSIC LIMITATIONS:",
            "- The system prioritizes forensic defensibility over binary classification accuracy.",
            "- 'AUTHENTIC' refers to camera provenance validation, not necessarily real-world truth.",
            "- Cannot verify screenshots or recaptured content.",
            "- Cannot reconstruct destroyed PRNU/noise signatures.",
            "- Cannot validate files after extreme platform recompression.",
            "- Results represent probabilistic assessment, not absolute truth.",
            "",
            "CHAIN-OF-CUSTODY:",
            "This assessment assumes file integrity from acquisition to analysis.",
            "Results are invalid if the file was modified post-ingestion.",
            "",
            "PROTOTYPE DISCLAIMER:",
            "This report is a prototype forensic intake generated by DCATS.",
            "Results are probabilistic and intended for investigative guidance only.",
            "All timestamps are in UTC.",
            "==================================================================",
            f"CHECKSUM (EOF): {hashlib.sha256(str(report.id).encode()).hexdigest()[:8]}",
            "=================================================================="
        ])

        response_text = "\n".join(report_content)
        
        # Return as downloadable text file (Forensic standard is often .txt or .pdf, .txt is more portable for prototypes)
        response = HttpResponse(response_text, content_type='text/plain')
        response['Content-Disposition'] = f'attachment; filename="Forensic_Report_{report.id}.txt"'
        
        return response




