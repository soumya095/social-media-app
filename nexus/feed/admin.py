from django.contrib import admin
from django.contrib import admin
from .models import FeedItem


@admin.register(FeedItem)
class FeedItemAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'relevance_score', 'created_at']

# Register your models here.
