from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ScanViewSet

router = DefaultRouter()
router.register(r'', ScanViewSet, basename='scan')
# Logs are fetched via v1/logs/ (SystemLogViewSet is in scans/views.py)
# registered in the main dcats_backend/urls.py for correct path.

urlpatterns = [
    path('', include(router.urls)),
]



