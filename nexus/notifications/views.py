from django.shortcuts import render
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import permissions

from .models import Notification
from .serializers import NotificationSerializer


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def notification_list(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related('sender', 'sender__profile')[:50]
    serializer = NotificationSerializer(notifications, many=True)
    unread_count = Notification.objects.filter(
        recipient=request.user, is_read=False
    ).count()
    return Response({
        'notifications': serializer.data,
        'unread_count': unread_count
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_read(request):
    Notification.objects.filter(
        recipient=request.user, is_read=False
    ).update(is_read=True)
    return Response({'status': 'ok'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def unread_count(request):
    count = Notification.objects.filter(
        recipient=request.user, is_read=False
    ).count()
    return Response({'unread_count': count})

# Create your views here.
