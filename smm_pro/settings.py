from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

# =========================================================
# SECURITY
# =========================================================

SECRET_KEY = 'django-insecure-change-this-in-production'

DEBUG = True

ALLOWED_HOSTS = [
    "127.0.0.1",
    "localhost",
    ".ngrok-free.app",
    ".ngrok.io",
    ".ngrok-free.dev",
]

# =========================================================
# APPLICATIONS
# =========================================================

INSTALLED_APPS = [
    'jazzmin',

    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'panel.apps.PanelConfig',   # 🔥 مهم لتشغيل signals
]

# =========================================================
# LOGIN
# =========================================================

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'new_order'
LOGOUT_REDIRECT_URL = 'login'

# =========================================================
# CSRF
# =========================================================

CSRF_TRUSTED_ORIGINS = [
    "https://*.ngrok-free.app",
    "https://*.ngrok-free.dev",
    "https://*.ngrok.io",
]

# =========================================================
# JAZZMIN
# =========================================================

JAZZMIN_SETTINGS = {
    "site_title": "SMM FLASH",
    "site_header": "SMM FLASH ADMIN",
    "site_brand": "SMM FLASH",
    "welcome_sign": "Welcome to SMM FLASH Panel",
    "copyright": "SMM FLASH",

    "search_model": [
        "auth.User",
        "panel.Order",
        "panel.Service",
        "panel.Category",
        "panel.Deposit",
        "panel.Ticket",
    ],

    "topmenu_links": [
        {"name": "Main Website", "url": "/"},
    ],

    "show_sidebar": True,
    "navigation_expanded": True,

    "order_with_respect_to": ["panel", "auth"],

    "icons": {
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "panel.Profile": "fas fa-user-circle",
        "panel.Category": "fas fa-layer-group",
        "panel.Service": "fas fa-bolt",
        "panel.Order": "fas fa-shopping-cart",
        "panel.Deposit": "fas fa-wallet",
        "panel.Ticket": "fas fa-ticket-alt",
        "panel.TicketReply": "fas fa-reply",
    },
}

# =========================================================
# THEME
# =========================================================

JAZZMIN_UI_TWEAKS = {
    "theme": "darkly",
    "dark_mode_theme": "darkly",
    "navbar": "navbar-dark",
    "sidebar": "sidebar-dark-primary",
    "accent": "accent-warning",
    "sidebar_nav_small_text": False,
    "sidebar_nav_child_indent": True,
}

# =========================================================
# MIDDLEWARE
# =========================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'smm_pro.urls'

# =========================================================
# TEMPLATES
# =========================================================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'panel.context_processors.global_settings',
            ],
        },
    },
]

# =========================================================
# DATABASE
# =========================================================

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# =========================================================
# PASSWORD VALIDATION
# =========================================================

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# =========================================================
# INTERNATIONALIZATION
# =========================================================

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Cairo'
USE_I18N = False
USE_TZ = True

# =========================================================
# STATIC FILES
# =========================================================

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / 'staticfiles'

# =========================================================
# MEDIA
# =========================================================

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# =========================================================
# DEFAULT PK
# =========================================================

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# =========================================================
# CURRENCY
# =========================================================

DEFAULT_CURRENCY = 'USD'
EGP_TO_USD_RATE = 54

# =========================================================
# UPLOAD LIMITS
# =========================================================

FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

# =========================================================
# SESSION
# =========================================================

SESSION_COOKIE_AGE = 1209600
SESSION_SAVE_EVERY_REQUEST = True

# =========================================================
# SECURITY
# =========================================================

X_FRAME_OPTIONS = 'SAMEORIGIN'
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True