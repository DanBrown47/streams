from django.contrib import admin
from .models import Video


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'genre', 'year', 'rating', 'views', 'uploaded_by', 'created_at')
    list_filter = ('genre', 'year', 'rating', 'created_at')
    search_fields = ('title', 'description', 'genre')
    readonly_fields = ('views', 'created_at', 'updated_at')
