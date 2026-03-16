from django.shortcuts import render
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import permissions

from posts.models import Post, Hashtag
from posts.serializers import PostSerializer, HashtagSerializer
from feed.services import get_trending_posts
from accounts.models import UserProfile
from accounts.serializers import UserProfileSerializer


@login_required
def explore_view(request):
    return render(request, 'explore/explore.html')


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def explore_api(request):
    query = request.GET.get('q', '')
    tab = request.GET.get('tab', 'trending')

    if query:
        # Search
        posts = Post.objects.filter(
            Q(caption__icontains=query) |
            Q(hashtags__name__icontains=query) |
            Q(author__username__icontains=query),
            is_archived=False
        ).distinct().select_related('author', 'author__profile').prefetch_related('media')[:30]
    elif tab == 'trending':
        posts = get_trending_posts(30)
    else:
        posts = Post.objects.filter(
            is_archived=False
        ).order_by('-created_at')[:30]

    serializer = PostSerializer(posts, many=True, context={'request': request})

    # Trending hashtags
    trending_tags = Hashtag.objects.annotate(
        usage_count=models.Count('posts')
    ).order_by('-usage_count')[:10]
    tags_serializer = HashtagSerializer(trending_tags, many=True)

    # Suggested creators
    from django.db.models import Count
    suggested = UserProfile.objects.exclude(
        user=request.user
    ).annotate(
        follower_count=Count('user__followers')
    ).order_by('-follower_count')[:6]
    creators_serializer = UserProfileSerializer(
        suggested, many=True, context={'request': request}
    )

    return Response({
        'posts': serializer.data,
        'trending_tags': tags_serializer.data,
        'suggested_creators': creators_serializer.data
    })


# Fix missing import
from django.db.models import Q
from django.db import models

# Create your views here.
