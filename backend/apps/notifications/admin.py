from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("channel", "recipient", "status", "sent_at", "feedback")
    list_filter = ("channel", "status")
