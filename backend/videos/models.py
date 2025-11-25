from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Video(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    video_file = models.FileField(upload_to='videos/')
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    duration = models.IntegerField(help_text='Duration in seconds', default=0)
    views = models.IntegerField(default=0)
    year = models.IntegerField(default=2024)
    rating = models.CharField(max_length=10, default='PG-13')
    genre = models.CharField(max_length=100, default='Drama')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='videos')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def increment_views(self):
        self.views += 1
        self.save(update_fields=['views'])
