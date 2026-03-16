from django.contrib import admin
from django.contrib import admin
from .models import Like


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'comment', 'reaction_type', 'created_at']
    list_filter = ['reaction_type', 'created_at']

# Register your models here.
