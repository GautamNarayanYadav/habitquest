from django.contrib import admin

from accounts.models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'total_xp', 'streak_freezes', 'reminder_enabled']
    search_fields = ['user__username']
