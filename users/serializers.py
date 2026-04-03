from django.contrib.auth import get_user_model
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

User = get_user_model()


def _available_roles():
    """
    Return a list of available role keys from the User model role field.
    e.g. ['viewer', 'analyst', 'admin']
    """
    try:
        return [choice[0] for choice in User._meta.get_field("role").choices]
    except Exception:
        # Fallback to common defaults if the field is not present for any reason.
        return ["viewer", "analyst", "admin"]


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for returning user information.

    - Read-only for password and date_joined.
    - Intended for admin listing and detail views.
    """
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "is_staff",
            "date_joined",
        )
        read_only_fields = ("id", "date_joined", "is_staff")


class UserCreateSerializer(serializers.ModelSerializer):
    """
    Serializer used to create users via API (admin only).

    - Accepts `password` and hashes it before saving.
    - Validates `role` against allowed choices.
    """
    password = serializers.CharField(write_only=True, required=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
            "role",
            "is_active",
        )
        read_only_fields = ("id",)

    def validate_role(self, value):
        allowed = _available_roles()
        if value not in allowed:
            raise serializers.ValidationError(
                {"error": _("Invalid role. Allowed values: {}").format(", ".join(allowed))}
            )
        return value

    def validate_password(self, value):
        # Basic password validation: minimum length enforced above; disallow all-digit passwords.
        if value.isdigit():
            raise serializers.ValidationError({"error": _("Password cannot be entirely numeric.")})
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer used to update a user (admin only).

    - If `password` is provided, it will be hashed and set.
    - Role validation is enforced.
    """
    password = serializers.CharField(write_only=True, required=False, allow_null=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
            "role",
            "is_active",
        )

    def validate_role(self, value):
        allowed = _available_roles()
        if value not in allowed:
            raise serializers.ValidationError(
                {"error": _("Invalid role. Allowed values: {}").format(", ".join(allowed))}
            )
        return value

    def validate(self, attrs):
        # If password explicitly provided as empty/null, remove it to avoid accidental clears.
        pwd = attrs.get("password", None)
        if pwd in ("", None):
            attrs.pop("password", None)
        return attrs

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance
