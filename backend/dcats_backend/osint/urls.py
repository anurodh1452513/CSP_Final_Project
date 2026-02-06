from django.urls import path
from .views import OSINTLookupView, OSINTStatusView, ReverseSearchView

urlpatterns = [
    path('lookup/', OSINTLookupView.as_view(), name='osint_lookup'),
    path('status/', OSINTStatusView.as_view(), name='osint_status'),
    path('reverse-search/', ReverseSearchView.as_view(), name='reverse_search'),
]



