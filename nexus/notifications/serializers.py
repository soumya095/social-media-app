from rest_framework import serializers
from .models import Notification
from accounts.serializers import UserMinimalSerializer


class NotificationSerializer(serializers.ModelSerializer):
    sender = UserMinimalSerializer(read_only=True)

    class Meta:
        model = Notification
        fields = ['id', 'sender', 'notification_type', 'text', 'link', 'is_read', 'created_at']