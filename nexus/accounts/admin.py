from django.contrib import admin
from .models import UserProfile, Follow


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'display_name', 'is_verified', 'created_at']
    list_filter = ['is_verified', 'is_private']
    search_fields = ['user__username', 'display_name']


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ['follower', 'following', 'created_at']
# Register your models here.
