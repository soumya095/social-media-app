from django.db import models
from django.db import models
from django.contrib.auth.models import User
from posts.models import Post
from comments.models import Comment
import uuid


class Like(models.Model):
    REACTION_TYPES = [
        ('like', '❤️'),
        ('fire', '🔥'),
        ('mind_blown', '🤯'),
        ('clap', '👏'),
        ('laugh', '😂'),
        ('sad', '😢'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes')
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE, related_name='likes', null=True, blank=True
    )
    comment = models.ForeignKey(
        Comment, on_delete=models.CASCADE, related_name='comment_likes', null=True, blank=True
    )
    reaction_type = models.CharField(max_length=12, choices=REACTION_TYPES, default='like')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [
            ('user', 'post'),
            ('user', 'comment'),
        ]
        indexes = [
            models.Index(fields=['post', 'reaction_type']),
        ]

    def __str__(self):
        target = self.post or self.comment
        return f"{self.user.username} {self.reaction_type} on {target}"

# Create your models here.
