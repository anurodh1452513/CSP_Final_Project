from rest_framework import viewsets, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import AuditLog, SecurityEvent
from .serializers import AuditLogSerializer, SecurityEventSerializer, LoginLogSerializer
from users.permissions import IsAuthorizedAdminPersonnel


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only ViewSet for audit logs.
    Only accessible by authorized admin personnel.
    """
    queryset = AuditLog.objects.all().select_related('user').order_by('-timestamp')
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthorizedAdminPersonnel]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['user__email', 'user__username', 'ip_address', 'action']
    ordering_fields = ['timestamp', 'action', 'user__email']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        """
        Optionally filter by action type, user, or date range.
        """
        queryset = super().get_queryset()
        
        # Filter by action
        action = self.request.query_params.get('action', None)
        if action:
            queryset = queryset.filter(action=action)
        
        # Filter by user
        user_id = self.request.query_params.get('user_id', None)
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)
        
        return queryset
    
    @action(detail=False, methods=['get'], url_path='login-logs')
    def login_logs(self, request):
        """
        Get only login-related audit logs.
        """
        logs = self.get_queryset().filter(action='LOGIN')
        
        # Apply pagination
        page = self.paginate_queryset(logs)
        if page is not None:
            serializer = LoginLogSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = LoginLogSerializer(logs, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='stats')
    def stats(self, request):
        """
        Get statistics about audit logs.
        """
        from django.db.models import Count
        from datetime import timedelta
        from django.utils import timezone
        
        # Get counts by action
        action_counts = AuditLog.objects.values('action').annotate(count=Count('id'))
        
        # Get recent login count (last 24 hours)
        yesterday = timezone.now() - timedelta(days=1)
        recent_logins = AuditLog.objects.filter(
            action='LOGIN',
            timestamp__gte=yesterday
        ).count()
        
        # Get unique users who logged in recently
        recent_users = AuditLog.objects.filter(
            action='LOGIN',
            timestamp__gte=yesterday
        ).values('user').distinct().count()
        
        return Response({
            'action_counts': list(action_counts),
            'recent_logins_24h': recent_logins,
            'unique_users_24h': recent_users,
            'total_logs': AuditLog.objects.count()
        })


class SecurityEventViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only ViewSet for security events.
    Only accessible by authorized admin personnel.
    Allows marking events as resolved.
    """
    queryset = SecurityEvent.objects.all().select_related('user').order_by('-timestamp')
    serializer_class = SecurityEventSerializer
    permission_classes = [IsAuthorizedAdminPersonnel]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['description', 'user__email', 'ip_address', 'event_type']
    ordering_fields = ['timestamp', 'severity', 'event_type']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        """
        Optionally filter by severity, event type, or resolved status.
        """
        queryset = super().get_queryset()
        
        # Filter by severity
        severity = self.request.query_params.get('severity', None)
        if severity:
            queryset = queryset.filter(severity=severity)
        
        # Filter by event type
        event_type = self.request.query_params.get('event_type', None)
        if event_type:
            queryset = queryset.filter(event_type=event_type)
        
        # Filter by resolved status
        resolved = self.request.query_params.get('resolved', None)
        if resolved is not None:
            resolved_bool = resolved.lower() in ['true', '1', 'yes']
            queryset = queryset.filter(resolved=resolved_bool)
        
        return queryset
    
    @action(detail=True, methods=['post'], url_path='mark-resolved')
    def mark_resolved(self, request, pk=None):
        """
        Mark a security event as resolved.
        """
        event = self.get_object()
        event.resolved = True
        event.save(update_fields=['resolved'])
        
        serializer = self.get_serializer(event)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='unresolved')
    def unresolved(self, request):
        """
        Get all unresolved security events.
        """
        events = self.get_queryset().filter(resolved=False)
        
        # Apply pagination
        page = self.paginate_queryset(events)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(events, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='stats')
    def stats(self, request):
        """
        Get statistics about security events.
        """
        from django.db.models import Count
        
        # Get counts by severity
        severity_counts = SecurityEvent.objects.values('severity').annotate(count=Count('id'))
        
        # Get counts by event type
        event_type_counts = SecurityEvent.objects.values('event_type').annotate(count=Count('id'))
        
        # Get unresolved count
        unresolved_count = SecurityEvent.objects.filter(resolved=False).count()
        
        return Response({
            'severity_counts': list(severity_counts),
            'event_type_counts': list(event_type_counts),
            'unresolved_count': unresolved_count,
            'total_events': SecurityEvent.objects.count()
        })



