"""
records.permissions

Permission classes for the records app.

Enforces role-based access:
 - Admin -> full access (create/update/delete/list/retrieve)
 - Analyst -> read-only access (list/retrieve)
 - Viewer -> no access to records

Django superusers and staff are treated as admin-level users for convenience.
"""
from typing import Optional

from rest_framework.permissions import BasePermission, SAFE_METHODS


def _get_role(user) -> Optional[str]:
    """Return the user's role if present; otherwise None."""
    return getattr(user, "role", None)


def _is_staff_or_superuser(user) -> bool:
    """Treat Django staff or superusers as admin-level users."""
    return bool(getattr(user, "is_staff", False) or getattr(user, "is_superuser", False))


class IsAdmin(BasePermission):
    """
    Allows access only to admin users.

    Admin is defined as:
      - Django superuser or staff, OR
      - user.role == 'admin'
    """

    message = "Admin privileges are required to perform this action."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not getattr(user, "is_authenticated", False):
            return False
        if _is_staff_or_superuser(user):
            return True
        return _get_role(user) == "admin"

    def has_object_permission(self, request, view, obj) -> bool:
        # Admins allowed for all object-level operations as well
        return self.has_permission(request, view)


class IsAnalystOrAdmin(BasePermission):
    """
    Allows read-only access to analysts and full access to admins.

    Behavior:
      - Admin (staff/superuser or role == 'admin'): allowed for any method.
      - Analyst (role == 'analyst'): allowed only SAFE_METHODS (GET, HEAD, OPTIONS).
      - Others: denied.
    """

    message = "You must be an analyst (read-only) or an admin to access this resource."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not getattr(user, "is_authenticated", False):
            return False

        # Admin-level users get full access
        if _is_staff_or_superuser(user) or _get_role(user) == "admin":
            return True

        # Analysts can perform only safe/read-only methods
        if _get_role(user) == "analyst" and request.method in SAFE_METHODS:
            return True

        return False

    def has_object_permission(self, request, view, obj) -> bool:
        # Same policy at the object level
        return self.has_permission(request, view)
