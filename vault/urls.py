from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SecureNoteViewSet, RegisterView

router = DefaultRouter()
router.register(r'notes', SecureNoteViewSet, basename='note')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', RegisterView.as_view(), name='register'),
]