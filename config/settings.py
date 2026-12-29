import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# Локальный файл .env (в git не попадает): строки КЛЮЧ=значение. Переменные окружения сервера главнее.
_env = BASE_DIR / '.env'
if _env.exists():
    for _line in _env.read_text(encoding='utf-8').splitlines():
        _key, _sep, _value = _line.partition('=')
        if _sep and not _line.lstrip().startswith('#'):
            os.environ.setdefault(_key.strip(), _value.strip())

# На сервере задайте переменные окружения:
#   DJANGO_DEBUG=0, DJANGO_SECRET_KEY=<длинная случайная строка>,
#   DJANGO_HOSTS=technivex.kz,www.technivex.kz
DEBUG = os.environ.get('DJANGO_DEBUG', '1') == '1'
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'dev-only-not-for-production' if DEBUG else '')
if not SECRET_KEY:
    raise ImproperlyConfigured('Задайте переменную окружения DJANGO_SECRET_KEY')
ALLOWED_HOSTS = [h for h in os.environ.get('DJANGO_HOSTS', '').split(',') if h]
if not DEBUG:
    CSRF_TRUSTED_ORIGINS = [f'https://{h}' for h in ALLOWED_HOSTS]
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    'shop',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
        'shop.context.contacts',
    ]},
}]

DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.' + name}
    for name in ('MinimumLengthValidator', 'CommonPasswordValidator', 'NumericPasswordValidator')
]

LANGUAGE_CODE = 'ru'
TIME_ZONE = 'Asia/Almaty'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Фотографии товаров, загруженные через админку
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# === Куда дублируются заявки (кроме админки). Пустое значение = канал выключен. ===
# Почта Gmail: EMAIL_HOST_USER = ящик-отправитель, EMAIL_HOST_PASSWORD = пароль приложения Google
# (myaccount.google.com/apppasswords), LEADS_EMAIL = куда слать (по умолчанию тот же ящик, можно через запятую).
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
EMAIL_TIMEOUT = 15
DEFAULT_FROM_EMAIL = f'Technivex <{EMAIL_HOST_USER}>' if EMAIL_HOST_USER else 'webmaster@localhost'
LEADS_EMAIL = [a.strip() for a in os.environ.get('LEADS_EMAIL', EMAIL_HOST_USER).split(',') if a.strip()]
# Google Таблица: адрес веб-приложения Apps Script (integrations/google_sheet.gs) и общий секрет.
LEADS_SHEET_URL = os.environ.get('LEADS_SHEET_URL', '')
LEADS_SHEET_TOKEN = os.environ.get('LEADS_SHEET_TOKEN', '')
# Адрес сайта для ссылок на заявку в админке из письма и таблицы.
SITE_URL = os.environ.get('SITE_URL', 'http://127.0.0.1:8000').rstrip('/')
LEADS_ASYNC = True  # отправлять в фоне, чтобы посетитель не ждал почту и таблицу

LOGGING = {
    'version': 1, 'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'loggers': {'shop.notify': {'handlers': ['console'], 'level': 'INFO'}},
}
