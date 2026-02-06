from django.urls import path
from .views import (
    AIScanUploadView, 
    upload_and_scan,
    unified_analyze,
    UnifiedAnalyzeView,
    system_capabilities,
    SystemCapabilitiesView,
    scan_url,
    UrlScanView
)

urlpatterns = [
    # Legacy endpoints (backward compatibility)
    path('upload_scan/', AIScanUploadView.as_view(), name='ai_scan_upload'),
    path("scan-file/", upload_and_scan, name="upload_and_scan"),
    
    # New unified detection endpoints
    path("analyze/", unified_analyze, name="unified_analyze"),
    path("analyze-drf/", UnifiedAnalyzeView.as_view(), name="unified_analyze_drf"),
    
    # System capabilities
    path("capabilities/", system_capabilities, name="system_capabilities"),
    path("capabilities-drf/", SystemCapabilitiesView.as_view(), name="system_capabilities_drf"),
    
    # URL Scan
    path("scan-url/", scan_url, name="scan_url"),
    path("scan-url-drf/", UrlScanView.as_view(), name="scan_url_drf"),
]



