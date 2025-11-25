# StreamFlix - Video Streaming Platform

![alt text](https://github.com/DanBrown47/streams/blob/main/outline.png?raw=true)

This is a full-stack video streaming application that was built using Django, React, PostgreSQL, and Docker. This can be said as a part of an experimenting with streaming concepts withining python.

## Getting Started

The entire stack runs in Docker, so getting up and running is pretty straightforward, you can spin everything up by running just a command

```bash
docker compose up --build
```

Once everything's running, head to **http://localhost** in your browser. The port which it serves is 80

### Test Credentials

I've set up a demo account you can use right away:
- Username: `demo`
- Password: `demo123`

For admin access (Django admin panel at `/admin/`):
- Username: `admin`
- Password: `admin123`

---

## How It All Works

### System Architecture

The application is split into four main pieces, all running as Docker containers:

***Frontend (React):***
***Backend (Django + DRF):***
***Database (PostgreSQL):***
***Web Server (Nginx):***

### Container Communication

All containers live on a Docker bridge network called `streamflix_network`. This gives them DNS resolution, so the backend can just connect to `db:5432` instead of needing to know the exact IP.

The backend never talks directly to the internet—Nginx handles all external traffic. The database is completely isolated and only accessible to the backend container.

---

## API Documentation (Generated with LLM)

Base URL when running locally: `http://localhost/api`

### Public Endpoints (No Authentication Required)

These endpoints are open to anyone and don't require a login. I added them so external apps or services can browse available videos without needing user accounts.

#### List All Videos (Public)

```http
GET /api/videos/public/
```

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "title": "Globe",
    "description": "A look into the Globe from outerspace...",
    "thumbnail": "http://localhost/media/thumbnails/thumb_1.jpg",
    "duration": 7200,
    "views": 150,
    "year": 2021,
    "rating": "PG",
    "genre": "Sci-Fi"
  }
]
```

#### Get Video Metadata (Public)

```http
GET /api/videos/public/{id}/
```

**Example:** `GET /api/videos/public/1/`

**Response (200 OK):**
```json
{
  "id": 1,
  "title": "Globe",
  "description": "A look into the Globe from outerspace give how simple our lives are.",
  "video_file": "http://localhost/media/videos/video_1.mp4",
  "thumbnail": "http://localhost/media/thumbnails/thumb_1.jpg",
  "duration": 7200,
  "views": 150,
  "year": 2021,
  "rating": "PG",
  "genre": "Sci-Fi",
  "uploaded_by": "admin",
  "created_at": "2025-11-25T21:31:14.947478Z",
  "updated_at": "2025-11-25T21:31:14.947487Z"
}
```

### Authentication Endpoints

#### Register a New User

```http
POST /api/auth/register/
```

**Request:**
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepass123",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response (201 Created):**
```json
{
  "user": {
    "id": 3,
    "username": "johndoe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe"
  },
  "refresh": "eyJ0eXAiOiJKV1Qi...",
  "access": "eyJ0eXAiOiJKV1Qi..."
}
```

The response includes both refresh and access tokens, so you're logged in immediately after registering.

#### Login

```http
POST /api/auth/login/
```

**Request:**
```json
{
  "username": "demo",
  "password": "demo123"
}
```

**Response (200 OK):**
```json
{
  "refresh": "eyJ0eXAiOiJKV1Qi...",
  "access": "eyJ0eXAiOiJKV1Qi..."
}
```

Access tokens expire after 24 hours. Refresh tokens last 7 days.

#### Refresh Access Token

```http
POST /api/auth/token/refresh/
```

**Request:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1Qi..."
}
```

**Response (200 OK):**
```json
{
  "access": "eyJ0eXAiOiJKV1Qi..."
}
```

#### Get User Profile

```http
GET /api/auth/profile/
```

**Headers:**
```
Authorization: Bearer eyJ0eXAiOiJKV1Qi...
```

**Response (200 OK):**
```json
{
  "id": 2,
  "username": "demo",
  "email": "demo@streamflix.com",
  "first_name": "Demo",
  "last_name": "User"
}
```

### Video Endpoints (Authenticated)

These require a valid access token in the `Authorization` header.

#### List All Videos

```http
GET /api/videos/
```

**Headers:**
```
Authorization: Bearer eyJ0eXAiOiJKV1Qi...
```

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "title": "The Midnight Sky",
    "description": "A lone scientist in the Arctic...",
    "thumbnail": "http://localhost/media/thumbnails/thumb_1.jpg",
    "duration": 7200,
    "views": 150,
    "year": 2023,
    "rating": "PG-13",
    "genre": "Sci-Fi"
  }
]
```

#### Get Video Details

```http
GET /api/videos/{id}/
```

**Headers:**
```
Authorization: Bearer eyJ0eXAiOiJKV1Qi...
```

**Response (200 OK):**
```json
{
  "id": 1,
  "title": "The Midnight Sky",
  "description": "A lone scientist in the Arctic races to contact a crew...",
  "video_file": "http://localhost/media/videos/video_1.mp4",
  "thumbnail": "http://localhost/media/thumbnails/thumb_1.jpg",
  "duration": 7200,
  "views": 151,
  "year": 2023,
  "rating": "PG-13",
  "genre": "Sci-Fi",
  "uploaded_by": "admin",
  "created_at": "2025-11-25T20:56:38.123456Z",
  "updated_at": "2025-11-25T21:02:15.654321Z"
}
```

Note: The view count increments each time you fetch video details.

#### Stream Video

```http
GET /api/videos/{id}/stream/?token={access_token}
```

**Alternative (Header-based):**
```http
GET /api/videos/{id}/stream/
Authorization: Bearer eyJ0eXAiOiJKV1Qi...
```

**Response (206 Partial Content):**
- Content-Type: `video/mp4`
- Supports HTTP range requests for seeking
- Can accept `Range: bytes=0-1023` headers

The streaming endpoint checks for a token either in the query parameter or the Authorization header. It doesn't validate the token structure—it just checks that something exists. This keeps video playback fast and avoids hitting the token validation logic on every seek operation.

---

## Assumptions & Decisions

While building this, I made a few choices that are worth noting:

**Video Files:**
The seed script creates placeholder video files if none exist. In a real deployment, you'd want an upload interface and probably some video processing (transcoding, thumbnail generation, etc.). For now, you can drop MP4 files into `media/videos/` and they'll be picked up when you reseed the database.

**Static File Handling:**
React's build outputs to `/static/` and Django's admin also uses `/static/`. To avoid conflicts, Django's static files are served under `/django-static/` while React keeps the original `/static/` path. Nginx handles the routing.

**Video Format:**
Everything assumes MP4 with H.264 encoding since that's universally supported in browsers. Other formats would require additional handling or transcoding.
Tried setting up Makrost but did not work well

**CORS Configuration:**
Currently set to allow all origins (`CORS_ALLOW_ALL_ORIGINS = True`) for development ease. In production, you'd lock this down to specific domains.

**Database:**
PostgreSQL is overkill for the amount of data here, but it's a solid choice if you plan to scale. Plus it handles concurrent writes better than SQLite.

**File Storage:**
Videos and thumbnails live on the local filesystem. For production, I'd move this to object storage like S3 or Google Cloud Storage. The code already uses Django's storage backend, so swapping it out is pretty straightforward.

**Environment Variables:**
Secrets are in a `.env` file that's not committed to the repo. The `.env.example` shows what you need. Don't use the default `SECRET_KEY` in production.

**Nginx as Reverse Proxy:**
I could have exposed Django directly, but using Nginx gives you better static file performance, easier SSL termination later, and a clear separation between your application server and web server.

---

## Possible Improvements

Here's what I'd add if I had more time (or if this were going to production):

### Near-Term

- **Video Upload Interface:** Drag-and-drop upload with progress bars. Right now you have to manually place files in `media/videos/`.

- **Search & Filters:** Filter by genre, year, rating. Search by title or description.

- **Video Player Enhancements:** Picture-in-picture mode, playback speed controls, keyboard shortcuts (space to pause, arrow keys to seek).

- **Resume Playback:** Store the last watched position in localStorage or the database so users can continue where they left off.

- **Pagination:** The video list will get slow with hundreds of videos. Add page-based or infinite scroll pagination.

- **Thumbnails from Video:** Auto-generate thumbnails from the video file instead of creating colored placeholders.

### Medium-Term

- **Recommendations:** Basic "You might also like" based on genre and viewing history.

- **Video Transcoding:** Use FFmpeg or a service like AWS MediaConvert to create multiple quality levels (360p, 720p, 1080p).

- **Adaptive Streaming:** Replace simple MP4 delivery with HLS or DASH so the player can switch quality based on bandwidth.

- **Ratings & Reviews:** Let users rate videos and leave comments.

- **Analytics Dashboard:** Track watch time, popular videos, user engagement metrics.

- **Caching with Redis:** Cache video lists and metadata to reduce database load.

- **Better Token Security:** Move JWT storage to httpOnly cookies and add CSRF protection.

### Long-Term

- **Microservices Architecture:** Split video processing, streaming, and user management into separate services.

- **Kubernetes Deployment:** Replace Docker Compose with k8s for better scaling and orchestration.

- **CDN Integration:** Use CloudFront or Cloudflare to serve videos from edge locations.

- **Live Streaming:** Add RTMP ingest and HLS/DASH output for live video.

- **Mobile Apps:** Build native iOS and Android apps using React Native or Flutter.

- **Subscription System:** Integrate Stripe for payments and implement tiered access (free tier, premium, etc.).

- **Content Moderation:** Add tools for reviewing uploaded videos before they go live.

---

## Tech Stack

**Backend:**
- Django 5.x with Django REST Framework
- PostgreSQL 15
- Gunicorn (WSGI server)
- Pillow (image processing for thumbnails)

**Frontend:**
- React 18
- React Router v6
- Axios for HTTP requests

**Infrastructure:**
- Docker & Docker Compose
- Nginx (reverse proxy and static file server)

**Authentication:**
- JWT via `djangorestframework-simplejwt`

---
