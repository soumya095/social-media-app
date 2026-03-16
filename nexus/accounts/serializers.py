from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, Follow


class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    avatar_url = serializers.ReadOnlyField()
    followers_count = serializers.ReadOnlyField()
    following_count = serializers.ReadOnlyField()
    posts_count = serializers.ReadOnlyField()
    is_following = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = [
            'id', 'username', 'display_name', 'bio', 'avatar', 'avatar_url',
            'cover_image', 'website', 'location', 'is_verified', 'is_private',
            'followers_count', 'following_count', 'posts_count', 'is_following',
            'created_at'
        ]

    def get_is_following(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Follow.objects.filter(
                follower=request.user, following=obj.user
            ).exists()
        return False


class UserMinimalSerializer(serializers.ModelSerializer):
    avatar_url = serializers.CharField(source='profile.avatar_url', read_only=True)
    display_name = serializers.CharField(source='profile.display_name', read_only=True)
    is_verified = serializers.BooleanField(source='profile.is_verified', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'avatar_url', 'display_name', 'is_verified']