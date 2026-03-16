from rest_framework import serializers
from .models import Post, PostMedia, Hashtag, SavedPost
from accounts.serializers import UserMinimalSerializer


class PostMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostMedia
        fields = ['id', 'file', 'media_type', 'order', 'width', 'height', 'duration']


class HashtagSerializer(serializers.ModelSerializer):
    posts_count = serializers.ReadOnlyField()

    class Meta:
        model = Hashtag
        fields = ['id', 'name', 'posts_count']


class PostSerializer(serializers.ModelSerializer):
    author = UserMinimalSerializer(read_only=True)
    media = PostMediaSerializer(many=True, read_only=True)
    hashtags = HashtagSerializer(many=True, read_only=True)
    likes_count = serializers.ReadOnlyField()
    comments_count = serializers.ReadOnlyField()
    is_liked = serializers.SerializerMethodField()
    is_saved = serializers.SerializerMethodField()
    time_ago = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            'id', 'author', 'caption', 'post_type', 'location',
            'media', 'hashtags', 'likes_count', 'comments_count',
            'is_liked', 'is_saved', 'view_count', 'time_ago',
            'allow_comments', 'created_at'
        ]

    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

    def get_is_saved(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return SavedPost.objects.filter(user=request.user, post=obj).exists()
        return False

    def get_time_ago(self, obj):
        from django.utils import timezone
        delta = timezone.now() - obj.created_at
        seconds = delta.total_seconds()
        if seconds < 60:
            return "just now"
        elif seconds < 3600:
            mins = int(seconds // 60)
            return f"{mins}m"
        elif seconds < 86400:
            hours = int(seconds // 3600)
            return f"{hours}h"
        elif seconds < 604800:
            days = int(seconds // 86400)
            return f"{days}d"
        else:
            weeks = int(seconds // 604800)
            return f"{weeks}w"


class PostCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ['caption', 'post_type', 'location', 'allow_comments']