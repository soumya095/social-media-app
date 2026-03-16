from rest_framework import serializers
from .models import Comment
from accounts.serializers import UserMinimalSerializer


class CommentSerializer(serializers.ModelSerializer):
    author = UserMinimalSerializer(read_only=True)
    likes_count = serializers.ReadOnlyField()
    replies_count = serializers.ReadOnlyField()
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            'id', 'post', 'author', 'parent', 'text',
            'likes_count', 'replies_count', 'replies',
            'is_edited', 'created_at'
        ]
        read_only_fields = ['post', 'author', 'is_edited']

    def get_replies(self, obj):
        if obj.parent is None:
            replies = obj.replies.all()[:3]
            return CommentSerializer(
                replies, many=True, context=self.context
            ).data
        return []