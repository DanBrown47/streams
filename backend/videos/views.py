from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404
from .models import Video
from .serializers import VideoSerializer, VideoListSerializer
import os


# Public endpoints (no authentication required)
class PublicVideoListView(generics.ListAPIView):
    """Public API to list all available videos"""
    queryset = Video.objects.all()
    serializer_class = VideoListSerializer
    permission_classes = [AllowAny]


class PublicVideoDetailView(generics.RetrieveAPIView):
    """Public API to fetch video metadata"""
    queryset = Video.objects.all()
    serializer_class = VideoSerializer
    permission_classes = [AllowAny]


# Authenticated endpoints (require login)
class VideoListView(generics.ListAPIView):
    queryset = Video.objects.all()
    serializer_class = VideoListSerializer
    permission_classes = [IsAuthenticated]


class VideoDetailView(generics.RetrieveAPIView):
    queryset = Video.objects.all()
    serializer_class = VideoSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.increment_views()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


@api_view(['GET'])
@permission_classes([])  # Disable DRF's default authentication
def stream_video(request, pk):
    # Check for token in query params OR Authorization header
    token = request.GET.get('token')
    if not token:
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header.replace('Bearer ', '')

    # Just check if token exists, don't validate it
    if not token:
        return HttpResponse(status=401)

    video = get_object_or_404(Video, pk=pk)
    video_path = video.video_file.path

    if not os.path.exists(video_path):
        return HttpResponse(status=404)

    range_header = request.META.get('HTTP_RANGE', '').strip()
    range_match = None
    if range_header:
        import re
        range_match = re.search(r'bytes=(\d+)-(\d*)', range_header)

    file_size = os.path.getsize(video_path)

    if range_match:
        first_byte = int(range_match.group(1))
        last_byte = int(range_match.group(2)) if range_match.group(2) else file_size - 1

        length = last_byte - first_byte + 1

        response = HttpResponse(status=206)
        response['Content-Type'] = 'video/mp4'
        response['Content-Range'] = f'bytes {first_byte}-{last_byte}/{file_size}'
        response['Accept-Ranges'] = 'bytes'
        response['Content-Length'] = str(length)

        with open(video_path, 'rb') as video_file:
            video_file.seek(first_byte)
            response.write(video_file.read(length))

        return response
    else:
        response = FileResponse(open(video_path, 'rb'), content_type='video/mp4')
        response['Content-Length'] = str(file_size)
        response['Accept-Ranges'] = 'bytes'
        return response
