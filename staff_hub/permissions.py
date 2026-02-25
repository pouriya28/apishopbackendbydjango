# staff_hub/permissions.py
from rest_framework.permissions import BasePermission

class IsStaffUser(BasePermission):
    """فقط کاربران is_staff=True دسترسی دارند"""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)