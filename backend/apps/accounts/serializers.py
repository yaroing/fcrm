from rest_framework import serializers

from apps.core.enums import Role

from .models import Organization, User


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ["id", "name", "slug", "is_active"]


class UserSerializer(serializers.ModelSerializer):
    """Représentation d'un utilisateur (lecture, /auth/me)."""

    organization = OrganizationSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "phone",
            "organization",
            "is_active",
            "can_access_psea",
        ]
        read_only_fields = ["id", "role", "organization", "can_access_psea"]


class UserAdminSerializer(serializers.ModelSerializer):
    """CRUD utilisateurs par l'ADMIN. Le mot de passe est haché (jamais en clair)."""

    password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=Role.choices)

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name",
            "role", "phone", "is_active", "password",
        ]

    def create(self, validated_data):
        from django.utils.crypto import get_random_string

        password = validated_data.pop("password", None) or get_random_string(12)
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance
