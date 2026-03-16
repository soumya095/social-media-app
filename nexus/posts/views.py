from django.shortcuts import render
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from .models import Post, PostMedia, SavedPost
from .serializers import PostSerializer, PostCreateSerializer


class PostPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'


@login_required
def post_create_view(request):
    return render(request, 'posts/create.html')


@login_required
def post_detail_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    post.view_count += 1
    post.save(update_fields=['view_count'])
    return render(request, 'posts/detail.html', {'post': post})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_post(request):
    serializer = PostCreateSerializer(data=request.data)
    if serializer.is_valid():
        post = serializer.save(author=request.user)

        # Handle file uploads
        files = request.FILES.getlist('files')
        for i, f in enumerate(files):
            media_type = 'video' if f.content_type.startswith('video') else 'image'
            PostMedia.objects.create(
                post=post,
                file=f,
                media_type=media_type,
                order=i
            )

        if len(files) > 1:
            post.post_type = 'carousel'
        elif files and files[0].content_type.startswith('video'):
            post.post_type = 'video'
        post.save()

        # Extract hashtags
        post.extract_hashtags()

        result = PostSerializer(post, context={'request': request})
        return Response(result.data, status=201)
    return Response(serializer.errors, status=400)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def toggle_like(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    from likes.models import Like

    reaction = request.data.get('reaction', 'like')
    like, created = Like.objects.get_or_create(
        user=request.user, post=post,
        defaults={'reaction_type': reaction}
    )

    if not created:
        like.delete()
        return Response({
            'status': 'unliked',
            'likes_count': post.likes_count
        })

    # Create notification
    if post.author != request.user:
        from notifications.models import Notification
        Notification.objects.create(
            recipient=post.author,
            sender=request.user,
            notification_type='like',
            text=f'@{request.user.username} liked your post',
            link=f'/post/{post.id}/'
        )

    return Response({
        'status': 'liked',
        'reaction': reaction,
        'likes_count': post.likes_count
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def toggle_save(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    saved, created = SavedPost.objects.get_or_create(
        user=request.user, post=post
    )
    if not created:
        saved.delete()
        return Response({'status': 'unsaved'})
    return Response({'status': 'saved'})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_comment(request, post_id):
    from comments.models import Comment
    from comments.serializers import CommentSerializer

    post = get_object_or_404(Post, id=post_id)
    text = request.data.get('text', '').strip()
    parent_id = request.data.get('parent_id')

    if not text:
        return Response({'error': 'Comment text required'}, status=400)

    parent = None
    if parent_id:
        parent = get_object_or_404(Comment, id=parent_id)

    comment = Comment.objects.create(
        post=post,
        author=request.user,
        parent=parent,
        text=text
    )

    # Create notification
    if post.author != request.user:
        from notifications.models import Notification
        notif_type = 'reply' if parent else 'comment'
        recipient = parent.author if parent else post.author
        Notification.objects.create(
            recipient=recipient,
            sender=request.user,
            notification_type=notif_type,
            text=f'@{request.user.username} {"replied to your comment" if parent else "commented on your post"}',
            link=f'/post/{post.id}/'
        )

    serializer = CommentSerializer(comment, context={'request': request})
    return Response(serializer.data, status=201)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_comments(request, post_id):
    from comments.models import Comment
    from comments.serializers import CommentSerializer

    post = get_object_or_404(Post, id=post_id)
    comments = Comment.objects.filter(post=post, parent=None).select_related('author', 'author__profile')
    serializer = CommentSerializer(comments, many=True, context={'request': request})
    return Response(serializer.data)
# Create your views here.
