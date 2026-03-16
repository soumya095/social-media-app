from django.db import models
from django.db import models
from django.contrib.auth.models import User
from posts.models import Post
import uuid


class FeedItem(models.Model):
    """Pre-computed feed items for fast retrieval."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feed_items')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='feed_appearances')
    relevance_score = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-relevance_score', '-created_at']
        unique_together = ('user', 'post')
        indexes = [
            models.Index(fields=['user', '-relevance_score', '-created_at']),
        ]

# Create your models here.
