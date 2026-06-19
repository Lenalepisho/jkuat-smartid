from django.urls import path
from . import views
urlpatterns = [
    path('login/',    views.LoginAPI.as_view(),    name='api_login'),
    path('register/', views.RegisterAPI.as_view(), name='api_register'),
    path('me/',       views.MeAPI.as_view(),       name='api_me'),
]
