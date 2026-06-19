from rest_framework import permissions
from .models import Role

class IsICTManager(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == Role.ICT_MANAGER)

class CanScan(permissions.BasePermission):
    """ICT Manager, Registrar, Hospital and Dean can scan QR codes."""
    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and u.role in {
            Role.ICT_MANAGER, Role.REGISTRAR, Role.HOSPITAL, Role.DEAN
        })

class ReadOnlyOrICT(permissions.BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated): return False
        if request.method in permissions.SAFE_METHODS: return True
        return request.user.role == Role.ICT_MANAGER
