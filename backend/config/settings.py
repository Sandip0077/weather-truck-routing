import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def comma_separated_env(name: str, default: str) -> list[str]:
    return [
        value.strip() for value in os.getenv(name, default).split(",") if value.strip()
    ]


SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "development-only-secret")
DEBUG = os.getenv("DJANGO_DEBUG", "false").lower() == "true"
ALLOWED_HOSTS = comma_separated_env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "routing",
    "api",
]
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = []
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {
    "default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}
}
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "weather-routing",
        # The heatmap requests 49 forecast hours per corridor point.
        "OPTIONS": {"MAX_ENTRIES": 100_000, "CULL_FREQUENCY": 2},
    }
}
USE_TZ = True
TIME_ZONE = "UTC"
STATIC_URL = "/static/"
CORS_ALLOWED_ORIGINS = comma_separated_env(
    "CORS_ALLOWED_ORIGINS", "http://localhost:5173"
)
CORS_ALLOW_ALL_ORIGINS = (
    os.getenv("CORS_ALLOW_ALL_ORIGINS", "false").lower() == "true"
    or "*" in CORS_ALLOWED_ORIGINS
)
if CORS_ALLOW_ALL_ORIGINS:
    CORS_ALLOWED_ORIGINS = []
REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    # This public assessment API has no user/session authentication. Explicitly
    # disabling DRF's defaults also avoids loading Django's auth models.
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "UNAUTHENTICATED_USER": None,
}
TRUCK_SPEED_FACTOR = float(os.getenv("TRUCK_SPEED_FACTOR", "0.9"))
WEATHER_CACHE_TTL_SECONDS = int(os.getenv("WEATHER_CACHE_TTL_SECONDS", "1800"))
MAPBOX_TOKEN = os.getenv("MAPBOX_TOKEN", "")
