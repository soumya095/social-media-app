from django.db import models
from django.db import models
from posts.models import Hashtag
import uuid


class TrendingHashtag(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    hashtag = models.OneToOneField(Hashtag, on_delete=models.CASCADE, related_name='trending')
    score = models.FloatField(default=0)
    post_count_24h = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-score']

    def __str__(self):
        return f"Trending: #{self.hashtag.name} (score: {self.score})"
# Create your models here.
