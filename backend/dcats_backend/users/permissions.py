from rest_framework import permissions


class IsAdminRole(permissions.BasePermission):
    """
    Custom permission to only allow admin users to access.
    """
    def has_permission(self, request, view):  # type: ignore[override]
        return (
            request.user and
            request.user.is_authenticated and
            hasattr(request.user, 'role') and
            request.user.role == 'ADMIN'
        )


class IsAuthorizedAdminPersonnel(permissions.BasePermission):
    """
    Custom permission to only allow admin users or superusers to access.
    """
    def has_permission(self, request, view):  # type: ignore[override]
        return (
            request.user and
            request.user.is_authenticated and
            (request.user.is_superuser or
             request.user.is_staff or
             (hasattr(request.user, 'role') and request.user.role == 'ADMIN'))
        )



