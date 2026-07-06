from rest_framework import serializers

from .models import Location, Program, ResponseTemplate, SLAConfig


class PublicProgramSerializer(serializers.ModelSerializer):
    class Meta:
        model = Program
        fields = ["id", "name"]


class PublicLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ["id", "name", "level"]


# --- Administration (ADMIN) ------------------------------------------------
class ProgramSerializer(serializers.ModelSerializer):
    class Meta:
        model = Program
        fields = [
            "id", "name", "description", "sla_standard_hours",
            "sla_urgent_hours", "is_active",
        ]


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ["id", "name", "parent", "level", "is_active"]


class SLAConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = SLAConfig
        fields = ["id", "feedback_type", "priority", "hours", "is_active"]


class ResponseTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResponseTemplate
        fields = ["id", "name", "feedback_type", "language", "content", "is_active"]
