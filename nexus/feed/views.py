from django.shortcuts import render
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import permissions

from posts.models import Post
from posts.serializers import PostSerializer
from accounts.models import Follow
from .services import get_recommended_posts


@login_required
def home_view(request):
    return render(request, 'feed/home.html')


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def feed_api(request):
    page = int(request.GET.get('page', 1))
    page_size = 10

    # Get posts from people user follows
    following_ids = Follow.objects.filter(
        follower=request.user
    ).values_list('following_id', flat=True)

    # Include user's own posts
    user_ids = list(following_ids) + [request.user.id]

    posts = Post.objects.filter(
        author_id__in=user_ids,
        is_archived=False
    ).select_related(
        'author', 'author__profile'
    ).prefetch_related(
        'media', 'hashtags', 'likes'
    )

    # If no following, show recommended
    if not following_ids:
        posts = get_recommended_posts(request.user)

    # Paginate
    start = (page - 1) * page_size
    end = start + page_size
    page_posts = posts[start:end]
    has_more = posts.count() > end

    serializer = PostSerializer(page_posts, many=True, context={'request': request})
    return Response({
        'posts': serializer.data,
        'has_more': has_more,
        'page': page
    })

# Create your views here.
