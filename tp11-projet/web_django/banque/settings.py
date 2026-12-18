import os
from pathlib import Path

from dotenv import dotenv_values

BASE_DIR = Path(__file__).resolve().parents[1]
config = dotenv_values(BASE_DIR.parent / "api/.env")
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY") or config.get("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("Exécutez preparer.py avant de lancer Django.")
API_KEY = os.getenv("API_KEY") or config.get("API_KEY", "")
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
DEBUG = False
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
ROOT_URLCONF = "banque.urls"
INSTALLED_APPS = ["django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
                  "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles", "fraude"]
MIDDLEWARE = ["django.middleware.security.SecurityMiddleware", "django.contrib.sessions.middleware.SessionMiddleware",
              "django.middleware.common.CommonMiddleware", "django.middleware.csrf.CsrfViewMiddleware",
              "django.contrib.auth.middleware.AuthenticationMiddleware", "django.contrib.messages.middleware.MessageMiddleware"]
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True,
              "OPTIONS": {"context_processors": ["django.template.context_processors.request",
                                                "django.contrib.auth.context_processors.auth",
                                                "django.contrib.messages.context_processors.messages"]}}]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}
STATIC_URL = "/static/"
LANGUAGE_CODE = "fr"
TIME_ZONE = "Africa/Casablanca"
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
