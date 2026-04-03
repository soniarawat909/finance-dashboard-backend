"""
users.urls

App-level URL routing for the `users` app.

This module registers the UserViewSet with a DRF router. The project includes
this app at the path `/api/users/` (see project-level urls). By registering
the viewset at the empty prefix we expose the following endpoints:

- GET  /api/users/    -> list users (admin only)
- POST /api/users/    -> create user (admin only)

Only the list and create actions are provided by the viewset.
"""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import UserViewSet

router = DefaultRouter()
# Register at the empty prefix so the included path `/api/users/` maps directly.
# basename is set to 'users' for consistent reverse lookup names.
router.register(r'', UserViewSet, basename='users')

urlpatterns = [
    path('', include(router.urls)),
]
