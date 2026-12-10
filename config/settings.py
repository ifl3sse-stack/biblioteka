
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Cargar variables del archivo .env local
load_dotenv(BASE_DIR / ".env")


# CONFIGURACIÓN GENERAL

SECRET_KEY = os.getenv(
    'DJANGO_SECRET_KEY',
    'clave-temporal-solo-para-desarrollo'
)

DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
    '.vercel.app',
]


# APLICACIONES

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'libros',
]


# MIDDLEWARE

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# CONFIGURACIÓN DE URLS

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# BASE DE DATOS

if os.getenv('TIDB_HOST'):

    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': os.getenv('TIDB_DATABASE', 'biblioteca'),
            'USER': os.getenv('TIDB_USER'),
            'PASSWORD': os.getenv('TIDB_PASSWORD'),
            'HOST': os.getenv('TIDB_HOST'),
            'PORT': os.getenv('TIDB_PORT', '4000'),
            'OPTIONS': {
                'charset': 'utf8mb4',
                'ssl': {
                    'ca': str(
                        BASE_DIR / 'certs' / 'isrgrootx1.pem'
                    ),
                },
            },
        }
    }

else:

    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': 'biblioteca',
            'USER': 'root',
            'PASSWORD': os.getenv('LOCAL_DB_PASSWORD', ''),
            'HOST': '127.0.0.1',
            'PORT': '3306',
            'OPTIONS': {
                'charset': 'utf8mb4',
                'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }


# VALIDACIÓN DE CONTRASEÑAS

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# IDIOMA Y HORARIO

LANGUAGE_CODE = 'es-mx'

TIME_ZONE = 'America/Cancun'

USE_I18N = True

USE_TZ = True


# ARCHIVOS ESTÁTICOS

STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'


# ARCHIVOS MULTIMEDIA

MEDIA_URL = '/media/'

MEDIA_ROOT = BASE_DIR / 'media'


# CONFIGURACIÓN DE USUARIOS

LOGIN_URL = '/login/'

LOGIN_REDIRECT_URL = '/ejemplares/'

LOGOUT_REDIRECT_URL = '/login/'


# CONFIGURACIÓN GENERAL

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
