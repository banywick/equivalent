from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EquivalentDataViewSet

router = DefaultRouter()
router.register(r'data', EquivalentDataViewSet, basename='equivalent')

urlpatterns = [
    path('', include(router.urls)),
]