from pathlib import Path
import os

# ---- Robust environ shim (works even if django-environ not installed) ----
try:
    import environ
except ImportError:
    class _EnvShim:
        def __init__(self, *args, **kwargs): ...
        def __call__(self, key, default=None): return os.getenv(key, default)
    environ = type("environ", (), {
        "Env": lambda *a, **k: _EnvShim(),
        "read_env": lambda *a, **k: None,
    })

BASE_DIR = Path(__file__).resolve().parent.parent
env = environ.Env(DEBUG=(bool, True))
if (BASE_DIR / ".env").exists():
    try:
        environ.read_env(BASE_DIR / ".env")
    except Exception:
        pass

# ---- Core ----
SECRET_KEY = env("SECRET_KEY", default="insecure-dev-key")
DEBUG = str(env("DEBUG", default=True)).lower() in ("1", "true", "yes", "on")

# Allow all for simplicity; tighten if you set a custom domain
ALLOWED_HOSTS = ["*"]

# Helpful for Django behind Render/other proxies
USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Add your deployment hosts here to avoid CSRF issues in forms
CSRF_TRUSTED_ORIGINS = [
    "https://*.onrender.com",
    "https://*.railway.app",
    "https://*.vercel.app",
    "https://localhost",
    "https://127.0.0.1",
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "rest_framework",
    "django_filters",

    "core",
    "ingest",
    "ml",
    "webapp",
    "accounts",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # WhiteNoise: keep right after SecurityMiddleware
    "whitenoise.middleware.WhiteNoiseMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {
        "context_processors": [
            "django.template.context_processors.debug",
            "django.template.context_processors.request",
            "django.contrib.auth.context_processors.auth",
            "django.contrib.messages.context_processors.messages",
        ],
    },
}]

WSGI_APPLICATION = "config.wsgi.application"

# ---- Database (Postgres via DATABASE_URL in prod; SQLite local fallback) ----
# Uses dj-database-url if available; otherwise simple SQLite.
# Example Postgres URL: postgres://USER:PWD@HOST:PORT/DBNAME
try:
    import dj_database_url
    default_sqlite_url = f"sqlite:///{(BASE_DIR / 'db.sqlite3').as_posix()}"
    DATABASES = {
        "default": dj_database_url.config(
            default=env("DATABASE_URL", default=default_sqlite_url),
            conn_max_age=600,
            ssl_require="postgres" in str(env("DATABASE_URL", default="")).lower(),
        )
    }
except Exception:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# ---- Static files ----
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Use STATICFILES_DIRS only if /static exists (prevents errors on servers)
_static_dir = BASE_DIR / "static"
STATICFILES_DIRS = [_static_dir] if _static_dir.exists() else []

# WhiteNoise production storage (hashed, compressed)
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# ---- DRF ----
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.BasicAuthentication",
    ],
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.OrderingFilter",
        "rest_framework.filters.SearchFilter",
    ],
}

# ---- App config ----
NODE_API_URL = env("NODE_API_URL", default="")
TIME_ZONE = env("TIME_ZONE", default="Asia/Kolkata")
USE_TZ = True

# ---- Auth / Sessions ----
AUTH_PASSWORD_VALIDATORS = []  # allow simple passwords in dev
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/"

SESSION_COOKIE_AGE = 86400  # 24h
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# ---- Email (dev) ----
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# ---- Security (recommended when DEBUG=False) ----
if not DEBUG:
    SECURE_HSTS_SECONDS = 60
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

# ---- Minimal logging (helpful on Render logs) ----
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO" if not DEBUG else "DEBUG",
    },
}
