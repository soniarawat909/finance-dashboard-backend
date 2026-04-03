from django.contrib.auth import get_user_model
from rest_framework import viewsets, mixins, status
from rest_framework.response import Response
from rest_framework.request import Request

from .serializers import UserSerializer, UserCreateSerializer
from .permissions import IsAdmin

User = get_user_model()


class UserViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    """
    User API viewset exposing:
      - GET /users/   -> list users (admin only)
      - POST /users/  -> create user (admin only)

    Access control:
      - Only users with the 'admin' role (or Django staff/superuser) may access.
    """
    queryset = User.objects.all().order_by("username")

    def get_permissions(self):
        # Enforce admin-only access for all actions in this viewset.
        return [IsAdmin()]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        return UserSerializer

    def list(self, request: Request, *args, **kwargs):
        """
        Return a list of users. Uses pagination if configured.
        Returns 403 if the requester is not an admin (handled by permissions).
        """
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page or queryset, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request: Request, *args, **kwargs):
        """
        Create a new user.

        Expected JSON body:
          {
            "username": "...",
            "email": "...",
            "password": "...",
            "role": "viewer|analyst|admin",
            "is_active": true|false (optional)
          }

        Validation errors return 400 with structure: {"error": <details>}
        """
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            # Keep error shape consistent with the project requirement.
            return Response({"error": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()
        output = UserSerializer(user).data
        return Response(output, status=status.HTTP_201_CREATED)
