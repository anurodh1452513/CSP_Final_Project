from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CaseViewSet, CaseNoteViewSet

router = DefaultRouter()
router.register(r'', CaseViewSet, basename='case')
router.register(r'notes', CaseNoteViewSet, basename='casenote')

urlpatterns = [
    path('', include(router.urls)),
]



