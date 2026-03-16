from django.db.models import Count, Q, F
from django.utils import timezone
from datetime import timedelta
from posts.models import Post


def get_recommended_posts(user, limit=50):
    """
    AI-inspired recommendation algorithm.
    Scores posts based on:
    - Recency
    - Engagement (likes, comments)
    - Author popularity
    - User interests (hashtags they've interacted with)
    """
    now = timezone.now()
    one_week_ago = now - timedelta(days=7)

    # Get hashtags user has interacted with
    from likes.models import Like
    liked_post_ids = Like.objects.filter(user=user).values_list('post_id', flat=True)
    user_hashtags = Post.objects.filter(
        id__in=liked_post_ids
    ).values_list('hashtags__name', flat=True).distinct()

    posts = Post.objects.filter(
        is_archived=False,
        created_at__gte=one_week_ago
    ).exclude(
        author=user
    ).annotate(
        engagement_score=Count('likes') + Count('comments') * 2,
        author_followers=Count('author__followers')
    ).select_related(
        'author', 'author__profile'
    ).prefetch_related(
        'media', 'hashtags', 'likes'
    )

    # Boost posts with matching hashtags
    if user_hashtags:
        posts = posts.annotate(
            hashtag_match=Count(
                'hashtags',
                filter=Q(hashtags__name__in=user_hashtags)
            )
        ).order_by('-hashtag_match', '-engagement_score', '-created_at')
    else:
        posts = posts.order_by('-engagement_score', '-created_at')

    return posts[:limit]


def get_trending_posts(limit=50):
    """Get posts trending in the last 24 hours."""
    now = timezone.now()
    day_ago = now - timedelta(hours=24)

    return Post.objects.filter(
        is_archived=False,
        created_at__gte=day_ago
    ).annotate(
        engagement=Count('likes') + Count('comments') * 2
    ).order_by('-engagement')[:limit]