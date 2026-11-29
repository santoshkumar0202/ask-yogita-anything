from django.contrib import admin
from .models import Message, SendLog, Report


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "recipient", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("body", "recipient__slug")


@admin.register(SendLog)
class SendLogAdmin(admin.ModelAdmin):
    list_display = ("sender", "recipient", "date", "created_at")
    list_filter = ("date",)
    search_fields = ("sender__username", "recipient__slug")


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("id", "message", "reporter", "reason", "resolved", "created_at")
    list_filter = ("resolved", "reason")
    search_fields = ("message__body",)