from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.response import Response

from .models import FinancialRecord
from .serializers import FinancialRecordSerializer
from .permissions import IsAdmin, IsAnalystOrAdmin


class FinancialRecordViewSet(viewsets.ModelViewSet):
    """
    ViewSet for FinancialRecord.

    Endpoints:
      - GET    /records/         -> list records (analyst + admin)
      - POST   /records/         -> create record (admin only)
      - GET    /records/{id}/    -> retrieve record (analyst + admin)
      - PUT    /records/{id}/    -> update record (admin only)
      - DELETE /records/{id}/    -> delete record (admin only)

    Filtering:
      - ?category=...
      - ?type=...       (income | expense)
      - ?date=YYYY-MM-DD

    Permission rules are enforced in get_permissions():
      - list, retrieve -> IsAnalystOrAdmin
      - create, update, destroy -> IsAdmin
    """

    queryset = FinancialRecord.objects.all().order_by("-date", "-created_at")
    serializer_class = FinancialRecordSerializer

    def get_permissions(self):
        """
        Dynamically choose permissions depending on the action.
        """
        if self.action in ("list", "retrieve"):
            permission_classes = [IsAnalystOrAdmin]
        else:
            # create, update, partial_update, destroy, etc.
            permission_classes = [IsAdmin]
        return [perm() for perm in permission_classes]

    def get_queryset(self):
        """
        Apply simple filtering based on query params: category, type, date.
        Exact matches are used per requirements.
        """
        qs = super().get_queryset()
        params = self.request.query_params

        category = params.get("category")
        type_ = params.get("type")
        date = params.get("date")

        if category:
            qs = qs.filter(category=category)
        if type_:
            qs = qs.filter(type=type_)
        if date:
            qs = qs.filter(date=date)

        return qs

    def list(self, request, *args, **kwargs):
        """
        List records. Analysts and admins can access.
        Returns paginated response when pagination is enabled.
        """
        qs = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        """
        Create a financial record. Admin only.
        If `user` is not provided in the payload, default to the requesting user.
        Validation errors are returned with 400 and shape: {"error": <details>}
        """
        data = request.data.copy()
        # If admin didn't provide a user in payload, default to the requester
        if not data.get("user"):
            data["user"] = request.user.pk

        serializer = self.get_serializer(data=data)
        if not serializer.is_valid():
            return Response({"error": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, pk=None, *args, **kwargs):
        """
        Retrieve a single record. Analysts and admins can access.
        """
        instance = get_object_or_404(self.get_queryset(), pk=pk)
        serializer = self.get_serializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def update(self, request, pk=None, *args, **kwargs):
        """
        Full update (PUT) of a record. Admin only per requirements.
        Returns 400 on validation errors with {"error": ...}.
        """
        instance = get_object_or_404(self.get_queryset(), pk=pk)
        # Use incoming payload as-is; require full replace (PUT semantics).
        serializer = self.get_serializer(instance, data=request.data)
        if not serializer.is_valid():
            return Response({"error": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        self.perform_update(serializer)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request, pk=None, *args, **kwargs):
        """
        Delete a record. Admin only.
        """
        instance = get_object_or_404(self.get_queryset(), pk=pk)
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)
