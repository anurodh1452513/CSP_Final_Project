from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Prefetch, Q, QuerySet
from .models import Case, CaseNote
from .serializers import CaseSerializer, CaseNoteSerializer

class CaseViewSet(viewsets.ModelViewSet):
    serializer_class = CaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self) -> QuerySet:  # type: ignore[override]
        user = self.request.user
        # Optimize: Use select_related and prefetch_related to avoid N+1 queries
        queryset: QuerySet[Case] = Case.objects.all().select_related('investigator').prefetch_related(
            Prefetch('notes', queryset=CaseNote.objects.select_related('author'))
        )
        
        if hasattr(user, 'role') and getattr(user, 'role', None) == 'ADMIN':
            return queryset
        return queryset.filter(Q(investigator=user) | Q(status='OPEN'))

    @action(detail=True, methods=['post'])
    def attach_evidence(self, request, pk=None):
        """Link a forensic scan record to this investigation case"""
        case = self.get_object()
        scan_id = request.data.get('scan_id')
        if not scan_id:
            return Response({'error': 'scan_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from scans.models import Scan
            scan = Scan.objects.get(pk=scan_id, is_deleted=False)
            case.linked_scans.add(scan)
            
            # Log the action
            from scans.models import SystemLog
            SystemLog.objects.create(
                user=self.request.user,
                action=f"Evidence Linked: Scan #{scan.id} to Case #{case.id}",
                level='INFO',
                ip_address=request.META.get('REMOTE_ADDR')
            )
            
            return Response({'status': 'evidence attached', 'case_id': case.id, 'scan_id': scan.id})
        except Scan.DoesNotExist:
            return Response({'error': 'Scan not found'}, status=status.HTTP_404_NOT_FOUND)

class CaseNoteViewSet(viewsets.ModelViewSet):
    serializer_class = CaseNoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self) -> QuerySet:  # type: ignore[override]
        queryset: QuerySet[CaseNote] = CaseNote.objects.all().select_related('case', 'author').filter(
            Q(case__investigator=self.request.user) | 
            Q(case__status='OPEN') | 
            Q(author=self.request.user)
        )
        
        # Filter by case_pk if provided in URL
        case_pk = self.kwargs.get('case_pk')
        if case_pk:
            queryset = queryset.filter(case_id=case_pk)
            
        return queryset

    def perform_create(self, serializer):
        # Get case_pk from URL if available
        case_pk = self.kwargs.get('case_pk')
        if case_pk:
            case = Case.objects.get(pk=case_pk)
            serializer.save(author=self.request.user, case=case)
        else:
            serializer.save(author=self.request.user)



