from rest_framework.permissions import BasePermission

from .models import Company


class IsAdminUser(BasePermission):
    message = 'Only TeamBoard admins can access usage summary.'

    def has_permission(self, request, view):
        user = getattr(request, 'user', None)

        if not user or not user.is_authenticated:
            return False

        try:
            return user.company.role == Company.Role.ADMIN
        except Company.DoesNotExist:
            return False