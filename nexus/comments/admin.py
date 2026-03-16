from django.contrib import admin
from django.contrib import admin
from .models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'post', 'text', 'created_at']
    list_filter = ['created_at']
    search_fields = ['text', 'author__username']

# Register your models here.
