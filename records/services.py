"""
Business logic / aggregation helpers for the records app.

This module provides functions used by the dashboard views to compute:
 - total income
 - total expense
 - net balance
 - category-wise totals (income, expense, net)

Functions accept either a QuerySet of FinancialRecord or filtering kwargs.
They return plain Python structures (dicts / list of dicts) using Decimal
for monetary values so callers (DRF serializers / views) can represent them
appropriately.

Usage examples:
    from records.services import get_summary, get_category_summary
    summary = get_summary()  # across all records
    cat_summary = get_category_summary(date='2023-03-01')

Design notes:
 - Aggregation is implemented using conditional SUM (Case/When) to avoid
   multiple queries.
 - Results ensure Decimal('0.00') for missing sums.
"""
from decimal import Decimal
from typing import Dict, Iterable, List, Optional, Union

from django.db.models import Case, DecimalField, F, Sum, Value, When
from django.db.models.query import QuerySet

from .models import FinancialRecord


def _zero() -> Decimal:
    return Decimal("0.00")


def _as_decimal(value: Optional[Union[Decimal, int, float]]) -> Decimal:
    """Normalize aggregated values to Decimal(2 places) and replace None with 0.00."""
    if value is None:
        return _zero()
    if isinstance(value, Decimal):
        return value
    try:
        return Decimal(value)
    except Exception:
        return _zero()


def _base_queryset(queryset: Optional[QuerySet] = None) -> QuerySet:
    """
    Return a starting queryset for aggregations. If `queryset` is provided,
    use it; otherwise use FinancialRecord.objects.all().
    """
    return queryset if queryset is not None else FinancialRecord.objects.all()


def get_summary(queryset: Optional[QuerySet] = None) -> Dict[str, Decimal]:
    """
    Compute total income, total expense and net balance across the given queryset.

    Args:
        queryset: optional QuerySet of FinancialRecord. If omitted, aggregates over all records.

    Returns:
        dict with keys: 'total_income', 'total_expense', 'net_balance' (Decimal values).
    """
    qs = _base_queryset(queryset)

    # Conditional aggregation: sum amount when type matches; otherwise 0
    aggregates = qs.aggregate(
        total_income=Sum(
            Case(When(type=FinancialRecord.TYPE_INCOME, then=F("amount")), default=Value(0), output_field=DecimalField())
        ),
        total_expense=Sum(
            Case(When(type=FinancialRecord.TYPE_EXPENSE, then=F("amount")), default=Value(0), output_field=DecimalField())
        ),
    )

    total_income = _as_decimal(aggregates.get("total_income"))
    total_expense = _as_decimal(aggregates.get("total_expense"))
    net_balance = total_income - total_expense

    return {"total_income": total_income, "total_expense": total_expense, "net_balance": net_balance}


def get_category_summary(queryset: Optional[QuerySet] = None) -> List[Dict[str, Union[str, Decimal]]]:
    """
    Compute category-wise totals.

    Aggregates per-category sums for income and expense and returns a list
    of dictionaries with:
        - category (str)
        - total_income (Decimal)
        - total_expense (Decimal)
        - net (Decimal)  # income - expense

    Args:
        queryset: optional QuerySet of FinancialRecord. If omitted, operates across all records.

    Returns:
        List[dict] sorted by net descending (highest net first).
    """
    qs = _base_queryset(queryset)

    # Group by category and compute conditional sums
    qs_by_cat = (
        qs.values("category")
        .annotate(
            total_income=Sum(
                Case(When(type=FinancialRecord.TYPE_INCOME, then=F("amount")), default=Value(0), output_field=DecimalField())
            ),
            total_expense=Sum(
                Case(When(type=FinancialRecord.TYPE_EXPENSE, then=F("amount")), default=Value(0), output_field=DecimalField())
            ),
        )
    )

    results: List[Dict[str, Union[str, Decimal]]] = []
    for row in qs_by_cat:
        category = row.get("category") or ""
        total_income = _as_decimal(row.get("total_income"))
        total_expense = _as_decimal(row.get("total_expense"))
        net = total_income - total_expense
        results.append(
            {
                "category": category,
                "total_income": total_income,
                "total_expense": total_expense,
                "net": net,
            }
        )

    # Sort by net descending (categories with highest net first)
    results.sort(key=lambda r: r["net"], reverse=True)
    return results


def get_summary_filtered(
    *,
    category: Optional[str] = None,
    type: Optional[str] = None,
    date: Optional[str] = None,
    queryset: Optional[QuerySet] = None,
) -> Dict[str, Decimal]:
    """
    Convenience wrapper that applies simple filters and returns the same structure
    as `get_summary`.

    Supported filter params:
      - category (exact match)
      - type (exact match: 'income' or 'expense')
      - date (ISO date string 'YYYY-MM-DD' matching the record's date field)

    Any parameter set to None will be ignored.

    Returns:
        dict with keys: 'total_income', 'total_expense', 'net_balance'
    """
    qs = _base_queryset(queryset)

    if category:
        qs = qs.filter(category=category)
    if type:
        qs = qs.filter(type=type)
    if date:
        # Expecting date in 'YYYY-MM-DD' format; let ORM validate/raise if invalid
        qs = qs.filter(date=date)

    return get_summary(qs)


def get_category_summary_filtered(
    *,
    category: Optional[str] = None,
    type: Optional[str] = None,
    date: Optional[str] = None,
    queryset: Optional[QuerySet] = None,
) -> List[Dict[str, Union[str, Decimal]]]:
    """
    Convenience wrapper that applies filters and returns category-wise summaries.

    Filters are applied BEFORE grouping by category. This allows consumers to
    request category summaries for a specific date or type if desired.
    """
    qs = _base_queryset(queryset)

    if category:
        qs = qs.filter(category=category)
    if type:
        qs = qs.filter(type=type)
    if date:
        qs = qs.filter(date=date)

    return get_category_summary(qs)
