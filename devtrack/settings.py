import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("DEVTRACK_DATA_DIR", BASE_DIR))
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or secrets.token_urlsafe()
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]
INSTALLED_APPS = ["issues"]
ROOT_URLCONF = "devtrack.urls"
MIDDLEWARE = ["django.middleware.common.CommonMiddleware"]
