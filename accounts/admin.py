from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "slug", "display_name", "allow_messages", "created_at")
    search_fields = ("user__username", "slug", "display_name")
    list_filter = ("allow_messages",)