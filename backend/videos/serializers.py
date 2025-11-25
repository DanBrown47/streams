from rest_framework import serializers
from .models import Video


class VideoSerializer(serializers.ModelSerializer):
    uploaded_by = serializers.StringRelatedField()

    class Meta:
        model = Video
        fields = [
            'id', 'title', 'description', 'video_file', 'thumbnail',
            'duration', 'views', 'year', 'rating', 'genre',
            'uploaded_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'views', 'uploaded_by', 'created_at', 'updated_at']


class VideoListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Video
        fields = [
            'id', 'title', 'description', 'thumbnail',
            'duration', 'views', 'year', 'rating', 'genre'
        ]
