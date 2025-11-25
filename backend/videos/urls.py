from django.urls import path
from .views import (
    VideoListView,
    VideoDetailView,
    stream_video,
    PublicVideoListView,
    PublicVideoDetailView
)

urlpatterns = [
    # Public endpoints (no authentication)
    path('public/', PublicVideoListView.as_view(), name='public-video-list'),
    path('public/<int:pk>/', PublicVideoDetailView.as_view(), name='public-video-detail'),

    # Authenticated endpoints
    path('', VideoListView.as_view(), name='video-list'),
    path('<int:pk>/', VideoDetailView.as_view(), name='video-detail'),
    path('<int:pk>/stream/', stream_video, name='video-stream'),
]
