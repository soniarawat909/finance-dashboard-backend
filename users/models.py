"""
users.models

Custom User model extending Django's AbstractUser to add a `role` field
and provide convenient role-checking properties.

Roles:
 - viewer  : can only access dashboard summary APIs
 - analyst : can view financial records + dashboard
 - admin   : full access (manage users and records)

Note:
 - `is_active` is already provided by AbstractUser and is used normally.
 - Ensure `AUTH_USER_MODEL = "users.User"` is configured in project settings.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    ROLE_VIEWER = "viewer"
    ROLE_ANALYST = "analyst"
    ROLE_ADMIN = "admin"

    ROLE_CHOICES = (
        (ROLE_VIEWER, _("Viewer")),
        (ROLE_ANALYST, _("Analyst")),
        (ROLE_ADMIN, _("Admin")),
    )

    role = models.CharField(
        max_length=16,
        choices=ROLE_CHOICES,
        default=ROLE_VIEWER,
        help_text=_("Role determines access level: viewer, analyst, admin"),
    )

    # `is_active` is inherited from AbstractUser.

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")
        ordering = ("username",)

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"

    @property
    def is_viewer(self) -> bool:
        """True when the user's role is 'viewer'."""
        return self.role == self.ROLE_VIEWER

    @property
    def is_analyst(self) -> bool:
        """True when the user's role is 'analyst'."""
        return self.role == self.ROLE_ANALYST

    @property
    def is_admin(self) -> bool:
        """True when the user's role is 'admin'."""
        return self.role == self.ROLE_ADMIN
