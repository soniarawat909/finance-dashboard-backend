from decimal import Decimal
from typing import Any, Dict, List, Optional

from django.db.models.query import QuerySet

from records.models import FinancialRecord
from records import services as record_services


def _build_filtered_queryset(
    category: Optional[str] = None,
    type: Optional[str] = None,
    date: Optional[str] = None,
) -> QuerySet:
    """
    Build a queryset for FinancialRecord applying simple exact-match filters.

    Args:
        category: exact category match (optional)
        type: exact type match (optional) - expected 'income' or 'expense'
        date: exact date match in 'YYYY-MM-DD' format (optional)

    Returns:
        QuerySet[FinancialRecord]
    """
    qs = FinancialRecord.objects.all()
    if category:
        qs = qs.filter(category=category)
    if type:
        qs = qs.filter(type=type)
    if date:
        qs = qs.filter(date=date)
    return qs


def get_dashboard_summary(
    *,
    category: Optional[str] = None,
    type: Optional[str] = None,
    date: Optional[str] = None,
) -> Dict[str, Decimal]:
    """
    Compute the main dashboard summary values.

    Returns a dict:
      {
        "total_income": Decimal(...),
        "total_expense": Decimal(...),
        "net_balance": Decimal(...)
      }

    Filters may be provided and will be applied before aggregation.

    This function delegates the heavy lifting to the records.services layer so
    that aggregation logic remains centralized.
    """
    qs = _build_filtered_queryset(category=category, type=type, date=date)
    summary = record_services.get_summary(qs)
    return summary


def get_category_summary(
    *,
    category: Optional[str] = None,
    type: Optional[str] = None,
    date: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Compute category-wise totals.

    Returns a list of objects:
      [
        {
          "category": <str>,
          "total_income": Decimal(...),
          "total_expense": Decimal(...),
          "net": Decimal(...)
        },
        ...
      ]

    Filters may be provided and will be applied BEFORE grouping so consumers can
    request, for example, the category breakdown for a specific date or type.
    """
    qs = _build_filtered_queryset(category=category, type=type, date=date)
    category_summary = record_services.get_category_summary(qs)
    return category_summary
