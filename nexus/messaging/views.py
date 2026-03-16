from django.shortcuts import render
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import permissions

from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer


@login_required
def chat_view(request, conversation_id=None):
    conversations = request.user.conversations.all()
    active_conversation = None
    if conversation_id:
        active_conversation = get_object_or_404(Conversation, id=conversation_id)
    context = {
        'conversations': conversations,
        'active_conversation': active_conversation,
    }
    return render(request, 'messaging/chat.html', context)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def conversation_list(request):
    convos = request.user.conversations.all().prefetch_related('participants', 'messages')
    serializer = ConversationSerializer(convos, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def start_conversation(request):
    username = request.data.get('username')
    target = get_object_or_404(User, username=username)

    # Check if conversation already exists
    existing = Conversation.objects.filter(
        participants=request.user
    ).filter(participants=target)

    if existing.exists():
        conv = existing.first()
    else:
        conv = Conversation.objects.create()
        conv.participants.add(request.user, target)

    serializer = ConversationSerializer(conv, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_messages(request, conversation_id):
    convo = get_object_or_404(Conversation, id=conversation_id, participants=request.user)
    messages = convo.messages.select_related('sender', 'sender__profile')

    # Mark as read
    messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)

    serializer = MessageSerializer(messages, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def send_message(request, conversation_id):
    convo = get_object_or_404(Conversation, id=conversation_id, participants=request.user)
    text = request.data.get('text', '').strip()

    if not text:
        return Response({'error': 'Message text required'}, status=400)

    msg = Message.objects.create(
        conversation=convo,
        sender=request.user,
        text=text
    )
    convo.save()  # Update updated_at

    serializer = MessageSerializer(msg)
    return Response(serializer.data, status=201)

# Create your views here.
