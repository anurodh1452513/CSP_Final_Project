from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Report
from .serializers import ReportSerializer
from scans.models import Scan


class ReportViewSet(viewsets.ModelViewSet):
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter reports by current user or show all for admins"""
        user = self.request.user
        if hasattr(user, 'role') and user.role == 'ADMIN':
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
            scan = Scan.objects.get(id=scan_id, user=request.user)
        except Scan.DoesNotExist:
            return Response(
                {'error': 'Scan not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check if report already exists
        if hasattr(scan, 'report'):
            return Response(
                ReportSerializer(scan.report).data,
                status=status.HTTP_200_OK
            )
        
        # Create new report
        report = Report.objects.create(
            title=f"Forensic Analysis: {scan.scan_title or scan.file_name}",
            generated_by=request.user,
            scan=scan,
            content=(
                f"Forensic Analysis Summary for {scan.scan_title or scan.file_name}\n"
                f"-------------------------------------------\n"
                f"Final Verdict: {scan.status}\n"
                f"AI Manipulation Score: {scan.ai_score*100:.1f}%\n"
                f"Tools Utilized: {', '.join(scan.result.get('tools_ran', []))}\n"
                f"Timestamp: {scan.result.get('timestamp', 'Unknown')}\n\n"
                f"Detailed findings are available in the attached forensic data blocks."
            )
        )
        
        return Response(
            ReportSerializer(report).data,
            status=status.HTTP_201_CREATED
        )
