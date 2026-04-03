from typing import Optional

from rest_framework.permissions import BasePermission, SAFE_METHODS


def _get_role(user) -> Optional[str]:
    """
    Safely return the role attribute from a user instance.
    AnonymousUser or other objects may not have `role`.
    """
    return getattr(user, "role", None)


def _is_staff_or_superuser(user) -> bool:
    """
    Consider Django superusers and staff as admin-level for permission checks.
    This provides convenient admin access for management users.
    """
    return bool(getattr(user, "is_superuser", False) or getattr(user, "is_staff", False))


class IsAdmin(BasePermission):
    """
    Permission class that allows access only to users with the 'admin' role,
    or to Django superusers/staff.

    Use this for endpoints that require full administrative privileges
    (creating/updating/deleting records, managing users).
    """

    message = "You must be an admin to perform this action."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not getattr(user, "is_authenticated", False):
            return False

        # Treat Django superuser/staff as admin-level
        if _is_staff_or_superuser(user):
            return True

        role = _get_role(user)
        return role == "admin"

    def has_object_permission(self, request, view, obj) -> bool:
        # Admins can perform any object-level action as well
        return self.has_permission(request, view)


class IsAnalystOrAdmin(BasePermission):
    """
    Permission that allows:
      - Admins: full access
      - Analysts: read-only access (SAFE_METHODS only)

    Use this for record listing and retrieval endpoints where analysts
    should be able to view data but not modify it.
    """

    message = "You must be an analyst (read-only) or an admin to access this resource."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not getattr(user, "is_authenticated", False):
            return False

        # Admin-level users have full access
        if _is_staff_or_superuser(user) or _get_role(user) == "admin":
            return True

        # Analysts may only perform safe/read-only operations
        if _get_role(user) == "analyst" and request.method in SAFE_METHODS:
            return True

        return False

    def has_object_permission(self, request, view, obj) -> bool:
        # Maintain the same policy at the object level
        return self.has_permission(request, view)


class IsViewer(BasePermission):
    """
    Strict permission allowing only users whose role is exactly 'viewer'.

    Note: Django superusers/staff are considered above viewer and are allowed
    by default (convenience for management).
    """

    message = "You must be a viewer to access this resource."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not getattr(user, "is_authenticated", False):
            return False

        if _is_staff_or_superuser(user):
            return True

        return _get_role(user) == "viewer"

    def has_object_permission(self, request, view, obj) -> bool:
        return self.has_permission(request, view)


class IsViewerOrAbove(BasePermission):
    """
    Permission for endpoints accessible by viewer, analyst, or admin roles.
    Useful for dashboard summary endpoints that all roles should be able to access.
    """

    message = "You do not have permission to access this resource."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not getattr(user, "is_authenticated", False):
            return False

        if _is_staff_or_superuser(user):
            return True

        role = _get_role(user)
        return role in {"viewer", "analyst", "admin"}

    def has_object_permission(self, request, view, obj) -> bool:
        return self.has_permission(request, view)
