from django.contrib import admin

from .models import Location, Program, ResponseTemplate, SLAConfig


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "is_active", "sla_standard_hours")
    list_filter = ("organization", "is_active")
    search_fields = ("name",)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "level", "parent", "organization", "is_active")
    list_filter = ("organization", "level", "is_active")
    search_fields = ("name",)


@admin.register(SLAConfig)
class SLAConfigAdmin(admin.ModelAdmin):
    list_display = ("feedback_type", "priority", "hours", "organization", "is_active")
    list_filter = ("organization", "feedback_type", "priority")


@admin.register(ResponseTemplate)
class ResponseTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "feedback_type", "language", "organization", "is_active")
    list_filter = ("organization", "language", "feedback_type")
