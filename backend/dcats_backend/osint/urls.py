from django.urls import path
from .views import OSINTLookupView, OSINTStatusView

urlpatterns = [
    path('lookup/', OSINTLookupView.as_view(), name='osint_lookup'),
    path('status/', OSINTStatusView.as_view(), name='osint_status'),
]
