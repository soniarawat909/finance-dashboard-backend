from typing import Optional

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .services import get_dashboard_summary, get_category_summary
from users.permissions import IsViewerOrAbove
from records.permissions import IsAnalystOrAdmin


class DashboardSummaryView(APIView):
    """
    GET /dashboard/summary/

    Returns:
      {
        "total_income": <decimal>,
        "total_expense": <decimal>,
        "net_balance": <decimal>
      }

    Accessible by: viewer, analyst, admin

    Supports optional query parameters for simple filtering:
      - category (exact match)
      - type     (exact match: "income" or "expense")
      - date     (exact match: "YYYY-MM-DD")
    """
    permission_classes = [IsViewerOrAbove]

    def get(self, request, *args, **kwargs):
        category: Optional[str] = request.query_params.get("category")
        type_: Optional[str] = request.query_params.get("type")
        date: Optional[str] = request.query_params.get("date")

        try:
            summary = get_dashboard_summary(category=category, type=type_, date=date)
            return Response(summary, status=status.HTTP_200_OK)
        except ValueError as exc:
            # Defensive: service may raise ValueError for invalid inputs
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as exc:
            # Generic server error - keep message minimal to avoid leaking internals
            return Response({"error": "Unable to compute summary"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DashboardCategorySummaryView(APIView):
    """
    GET /dashboard/category-summary/

    Returns a list of category-wise totals:
      [
        {
          "category": "<category>",
          "total_income": <decimal>,
          "total_expense": <decimal>,
          "net": <decimal>
        },
        ...
      ]

    Accessible by: analyst, admin

    Supports the same optional filters as the summary endpoint.
    """
    permission_classes = [IsAnalystOrAdmin]

    def get(self, request, *args, **kwargs):
        category: Optional[str] = request.query_params.get("category")
        type_: Optional[str] = request.query_params.get("type")
        date: Optional[str] = request.query_params.get("date")

        try:
            data = get_category_summary(category=category, type=type_, date=date)
            return Response(data, status=status.HTTP_200_OK)
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception:
            return Response({"error": "Unable to compute category summary"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
