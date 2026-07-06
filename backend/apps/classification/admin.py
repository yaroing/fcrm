from django.contrib import admin

from .models import Keyword


@admin.register(Keyword)
class KeywordAdmin(admin.ModelAdmin):
    list_display = ("keyword", "language", "category", "is_sensitive", "is_active")
    list_filter = ("organization", "language", "is_sensitive", "is_active")
    search_fields = ("keyword",)
