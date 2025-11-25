from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from videos.models import Video
from PIL import Image, ImageDraw, ImageFont
import os
from django.conf import settings

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with sample videos'

    def handle(self, *args, **kwargs):
        admin_user = User.objects.filter(username='admin').first()
        if not admin_user:
            self.stdout.write(self.style.ERROR('Admin user not found'))
            return

        videos_data = [
            {
                'title': 'Globe',
                'description': 'A look into the Globe from the outerspace give how simple out lives are.',
                'year': 2021,
                'rating': 'PG',
                'genre': 'Sci-Fi',
                'duration': 7200,
            },
            {
                'title': 'Science : The invention of microscopes and telescopes',
                'description': 'An expert documentary exploring the history and impact of microscopes and telescopes on scientific discovery.',
                'year': 2024,
                'rating': 'PG',
                'genre': 'Documentary',
                'duration': 5400,
            },
            {
                'title': 'Walk in the park',
                'description': 'A calming video showcasing a leisurely walk through a beautiful park during autumn.',
                'year': 2023,
                'rating': 'PG-13',
                'genre': '',
                'duration': 6900,
            },
            {
                'title': 'The Last Frontier',
                'description': 'Survivors of an apocalyptic event search for a new home across a desolate landscape.',
                'year': 2024,
                'rating': 'R',
                'genre': 'Action',
                'duration': 8100,
            },
            {
                'title': 'Quantum Paradox',
                'description': 'A physicist discovers a parallel universe and must prevent a catastrophic collision between worlds.',
                'year': 2024,
                'rating': 'PG-13',
                'genre': 'Sci-Fi',
                'duration': 7500,
            },
            {
                'title': 'Harmony Hills',
                'description': 'A heartwarming tale of a small town coming together to save their local theater.',
                'year': 2023,
                'rating': 'PG',
                'genre': 'Comedy',
                'duration': 6300,
            },
        ]

        media_root = settings.MEDIA_ROOT
        thumbnails_dir = os.path.join(media_root, 'thumbnails')
        videos_dir = os.path.join(media_root, 'videos')

        os.makedirs(thumbnails_dir, exist_ok=True)
        os.makedirs(videos_dir, exist_ok=True)

        # Get list of actual video files in the videos directory
        import glob
        available_videos = sorted(glob.glob(os.path.join(videos_dir, '*.mp4')))

        if not available_videos:
            self.stdout.write(self.style.WARNING('No .mp4 files found in media/videos directory'))
            # Create empty placeholder files if none exist
            for idx in range(1, len(videos_data) + 1):
                video_path = os.path.join(videos_dir, f'video_{idx}.mp4')
                if not os.path.exists(video_path):
                    with open(video_path, 'wb') as f:
                        f.write(b'')
                available_videos.append(video_path)

        for idx, video_data in enumerate(videos_data, 1):
            if Video.objects.filter(title=video_data['title']).exists():
                self.stdout.write(self.style.WARNING(f'Video "{video_data["title"]}" already exists'))
                continue

            thumbnail_filename = f'thumb_{idx}.jpg'
            thumbnail_path = os.path.join(thumbnails_dir, thumbnail_filename)

            # Use actual video file from directory
            if idx - 1 < len(available_videos):
                actual_video_path = available_videos[idx - 1]
                video_filename = os.path.basename(actual_video_path)
            else:
                # Fallback to creating new file if we run out of actual videos
                video_filename = f'video_{idx}.mp4'
                video_path = os.path.join(videos_dir, video_filename)
                if not os.path.exists(video_path):
                    with open(video_path, 'wb') as f:
                        f.write(b'')

            img = Image.new('RGB', (1280, 720), color=(20 + idx * 30, 20 + idx * 20, 40 + idx * 25))
            draw = ImageDraw.Draw(img)

            try:
                font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 60)
                small_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 30)
            except:
                font = ImageFont.load_default()
                small_font = ImageFont.load_default()

            title_bbox = draw.textbbox((0, 0), video_data['title'], font=font)
            title_width = title_bbox[2] - title_bbox[0]
            title_height = title_bbox[3] - title_bbox[1]
            title_x = (1280 - title_width) / 2
            title_y = (720 - title_height) / 2 - 50

            draw.text((title_x, title_y), video_data['title'], fill='white', font=font)

            genre_text = f"{video_data['genre']} • {video_data['year']}"
            genre_bbox = draw.textbbox((0, 0), genre_text, font=small_font)
            genre_width = genre_bbox[2] - genre_bbox[0]
            genre_x = (1280 - genre_width) / 2
            genre_y = title_y + title_height + 20

            draw.text((genre_x, genre_y), genre_text, fill='lightgray', font=small_font)

            img.save(thumbnail_path, 'JPEG')

            video = Video.objects.create(
                title=video_data['title'],
                description=video_data['description'],
                year=video_data['year'],
                rating=video_data['rating'],
                genre=video_data['genre'],
                duration=video_data['duration'],
                video_file=f'videos/{video_filename}',
                thumbnail=f'thumbnails/{thumbnail_filename}',
                uploaded_by=admin_user,
                views=idx * 150
            )

            self.stdout.write(self.style.SUCCESS(f'Created video: {video.title}'))

        self.stdout.write(self.style.SUCCESS('Database seeded successfully'))
