import os
from pathlib import Path

import pymysql
from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured

pymysql.install_as_MySQLdb()

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Vercel define VERCEL=1. En producción no se permite usar la clave temporal.
EN_VERCEL = os.getenv("VERCEL", "").lower() in {"1", "true", "yes"}
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if EN_VERCEL:
        raise ImproperlyConfigured(
            "Falta la variable DJANGO_SECRET_KEY en Vercel."
        )
    SECRET_KEY = "clave-temporal-solo-para-desarrollo"

DEBUG = os.getenv("DEBUG", "False" if EN_VERCEL else "True").lower() in {
    "1", "true", "yes", "on"
}

_hosts = os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,.vercel.app")
ALLOWED_HOSTS = [host.strip() for host in _hosts.split(",") if host.strip()]

_csrf = os.getenv("CSRF_TRUSTED_ORIGINS", "https://*.vercel.app")
CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in _csrf.split(",") if origin.strip()]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "libros",
]

# Cloudinary se activa solamente cuando están presentes las tres credenciales.
CLOUDINARY_CONFIGURED = all([
    os.getenv("CLOUDINARY_CLOUD_NAME"),
    os.getenv("CLOUDINARY_API_KEY"),
    os.getenv("CLOUDINARY_API_SECRET"),
])

if CLOUDINARY_CONFIGURED:
    INSTALLED_APPS += ["cloudinary_storage", "cloudinary"]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# En Vercel se exige TiDB: nunca se intenta conectar a localhost por accidente.
if os.getenv("TIDB_HOST"):
    DATABASES = {
        "default": {
            "ENGINE": "django_tidb",
            "NAME": os.getenv("TIDB_DATABASE", "biblioteca"),
            "USER": os.getenv("TIDB_USER"),
            "PASSWORD": os.getenv("TIDB_PASSWORD"),
            "HOST": os.getenv("TIDB_HOST"),
            "PORT": int(os.getenv("TIDB_PORT", "4000")),
            "CONN_MAX_AGE": 0,
            "OPTIONS": {
                "connect_timeout": 10,
                "ssl": {
                    "ca": str(BASE_DIR / "certs" / "isrgrootx1.pem")
                },
            },
        }
    }
elif EN_VERCEL:
    raise ImproperlyConfigured(
        "Faltan las variables TIDB_HOST, TIDB_USER y TIDB_PASSWORD en Vercel."
    )
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.getenv("LOCAL_DB_NAME", "biblioteca"),
            "USER": os.getenv("LOCAL_DB_USER", "root"),
            "PASSWORD": os.getenv("LOCAL_DB_PASSWORD", "admin"),
            "HOST": os.getenv("LOCAL_DB_HOST", "127.0.0.1"),
            "PORT": os.getenv("LOCAL_DB_PORT", "3306"),
            "OPTIONS": {
                "charset": "utf8mb4",
                "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es-mx"
TIME_ZONE = "America/Cancun"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# En producción y cuando haya credenciales locales, las imágenes se guardan
# en Cloudinary. Los archivos estáticos siguen sirviéndose con Django/Vercel.
if CLOUDINARY_CONFIGURED:
    CLOUDINARY_STORAGE = {
        "CLOUD_NAME": os.getenv("CLOUDINARY_CLOUD_NAME"),
        "API_KEY": os.getenv("CLOUDINARY_API_KEY"),
        "API_SECRET": os.getenv("CLOUDINARY_API_SECRET"),
        "SECURE": True,
    }
    STORAGES = {
        "default": {
            "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }
else:
    # En desarrollo sin Cloudinary se conservan los archivos en media/ local.
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }

    if EN_VERCEL:
        raise ImproperlyConfigured(
            "Faltan CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY y "
            "CLOUDINARY_API_SECRET en las variables de entorno de Vercel."
        )

LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/ejemplares/"
LOGOUT_REDIRECT_URL = "/login/"

if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
