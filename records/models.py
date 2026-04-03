"""
records.models

Defines the FinancialRecord model used by the finance dashboard backend.

Fields:
 - user: FK to the custom user model
 - amount: Decimal, must be > 0
 - type: 'income' or 'expense'
 - category: short string
 - date: date for the record (e.g. transaction date)
 - notes: optional text
 - created_at: auto timestamp when record was created
"""
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class FinancialRecord(models.Model):
    TYPE_INCOME = "income"
    TYPE_EXPENSE = "expense"

    TYPE_CHOICES = (
        (TYPE_INCOME, "Income"),
        (TYPE_EXPENSE, "Expense"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="financial_records",
        help_text="Owner/creator of the financial record",
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text="Positive monetary amount (greater than 0)",
    )
    type = models.CharField(
        max_length=10,
        choices=TYPE_CHOICES,
        help_text="Record type: income or expense",
    )
    category = models.CharField(max_length=100, help_text="Category or tag for the record")
    date = models.DateField(help_text="Date of the transaction")
    notes = models.TextField(blank=True, null=True, help_text="Optional notes")
    created_at = models.DateTimeField(auto_now_add=True, help_text="Record creation timestamp")

    class Meta:
        ordering = ["-date", "-created_at"]
        verbose_name = "Financial Record"
        verbose_name_plural = "Financial Records"
        indexes = [
            models.Index(fields=["date"]),
            models.Index(fields=["category"]),
            models.Index(fields=["type"]),
        ]

    def __str__(self):
        return f"{self.get_type_display()}: {self.amount} ({self.category}) on {self.date} by {self.user}"

    def clean(self):
        """
        Additional model-level validation: ensure amount > 0 and type is valid.
        DRF serializers will also perform validation, but this provides a safety
        net if the model is used directly.
        """
        super().clean()
        # amount validator already on the field handles <= 0 at the DB/field layer,
        # but we keep this for an explicit error message when using model.full_clean().
        if self.amount is not None and self.amount <= 0:
            from django.core.exceptions import ValidationError
            raise ValidationError({"amount": "Amount must be greater than 0."})

        if self.type not in dict(self.TYPE_CHOICES):
            from django.core.exceptions import ValidationError
            raise ValidationError({"type": "Type must be 'income' or 'expense'."})
