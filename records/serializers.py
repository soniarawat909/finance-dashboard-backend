from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import FinancialRecord

User = get_user_model()


class UserSimpleSerializer(serializers.ModelSerializer):
    """
    Minimal serializer to represent the user on read operations.
    """

    class Meta:
        model = User
        fields = ("id", "username", "email")


class FinancialRecordSerializer(serializers.ModelSerializer):
    """
    Serializer for FinancialRecord.

    - Validates `amount` > 0
    - Validates `type` is either 'income' or 'expense'
    - Accepts `user` as a PK on write, but returns nested user info on read.
    """

    # Accept user as a primary key when creating/updating records.
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())

    class Meta:
        model = FinancialRecord
        # expose all useful fields; created_at is read-only
        fields = (
            "id",
            "user",
            "amount",
            "type",
            "category",
            "date",
            "notes",
            "created_at",
        )
        read_only_fields = ("id", "created_at")

    def validate_amount(self, value):
        """
        Ensure amount is a positive number greater than 0.
        Return a plain error message which the view layer can wrap as needed.
        """
        # Ensure Decimal comparison is used to avoid float issues.
        if value is None:
            raise serializers.ValidationError("Amount is required.")
        try:
            if Decimal(value) <= Decimal("0"):
                raise serializers.ValidationError("Amount must be greater than 0.")
        except Exception:
            # If conversion fails, surface a clear error.
            raise serializers.ValidationError("Invalid amount format.")
        return value

    def validate_type(self, value):
        """
        Ensure type is one of the allowed choices.
        """
        allowed = {choice[0] for choice in FinancialRecord.TYPE_CHOICES}
        if value not in allowed:
            raise serializers.ValidationError("Type must be either 'income' or 'expense'.")
        return value

    def validate(self, attrs):
        """
        Additional cross-field validations can be placed here.
        """
        # Example: ensure category is present and non-empty
        category = attrs.get("category")
        if not category or not str(category).strip():
            raise serializers.ValidationError({"category": "Category is required."})
        return super().validate(attrs)

    def to_representation(self, instance):
        """
        Represent `user` as nested object on read for convenience.
        """
        rep = super().to_representation(instance)
        # Replace the user PK with a small nested object
        rep["user"] = UserSimpleSerializer(instance.user).data
        return rep
