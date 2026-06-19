from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'students', views.StudentIDViewSet, basename='students')
router.register(r'staff',    views.StaffIDViewSet,    basename='staff')

urlpatterns = [
    path('', include(router.urls)),
    path('scan/', views.scan_qr, name='api_scan'),
]
