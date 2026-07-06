from django.contrib import admin

from .models import (
    Attachment,
    CaseAction,
    Feedback,
    Referral,
    Response,
    Submitter,
)


class CaseActionInline(admin.TabularInline):
    model = CaseAction
    extra = 0
    can_delete = False
    readonly_fields = ("action_type", "actor", "old_status", "new_status", "description", "created_at")


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = (
        "tracking_code",
        "feedback_type",
        "status",
        "is_sensitive",
        "program",
        "assigned_to",
        "received_at",
    )
    list_filter = ("organization", "status", "feedback_type", "is_sensitive", "channel")
    search_fields = ("tracking_code", "message")
    readonly_fields = ("tracking_code", "received_at")
    inlines = [CaseActionInline]


@admin.register(Submitter)
class SubmitterAdmin(admin.ModelAdmin):
    # Champs perso chiffrés : on n'expose pas name/phone/email en liste.
    list_display = ("feedback", "is_anonymous", "consent_given", "preferred_language")
    list_filter = ("is_anonymous", "consent_given")


admin.site.register(Response)
admin.site.register(Referral)
admin.site.register(Attachment)
