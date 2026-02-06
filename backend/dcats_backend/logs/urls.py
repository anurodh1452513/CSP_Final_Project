from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet, SecurityEventViewSet

router = DefaultRouter()
router.register(r'audit', AuditLogViewSet, basename='audit-log')
router.register(r'security', SecurityEventViewSet, basename='security-event')

urlpatterns = [
    path('', include(router.urls)),
]



