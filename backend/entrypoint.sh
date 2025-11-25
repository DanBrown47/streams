#!/bin/bash

echo "Waiting for PostgreSQL..."
while ! nc -z db 5432; do
  sleep 0.1
done
echo "PostgreSQL started"

echo "Running migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Creating superuser if not exists..."
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@streamflix.com', 'admin123')
    print('Superuser created')
else:
    print('Superuser already exists')
END

echo "Creating demo user if not exists..."
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='demo').exists():
    User.objects.create_user('demo', 'demo@streamflix.com', 'demo123', first_name='Demo', last_name='User')
    print('Demo user created')
else:
    print('Demo user already exists')
END

echo "Seeding videos..."
python manage.py seed_videos

exec "$@"
