from django.contrib import admin
from django.contrib import admin
from .models import TrendingHashtag


@admin.register(TrendingHashtag)
class TrendingHashtagAdmin(admin.ModelAdmin):
    list_display = ['hashtag', 'score', 'post_count_24h', 'updated_at']
# Register your models here.
