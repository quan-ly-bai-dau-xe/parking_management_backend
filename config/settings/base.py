"""
Django settings for config project.
Shared core settings for all environments.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/topics/settings/
"""

from decimal import Decimal
from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Initialize environment variables
env = environ.Env(
    # Set casting and default values
    DEBUG=(bool, False),
    SECRET_KEY=(str, ""),
    ALLOWED_HOSTS=(list, []),
    POSTGRES_DB=(str, ""),
    POSTGRES_USER=(str, ""),
    POSTGRES_PASSWORD=(str, ""),
    POSTGRES_HOST=(str, ""),
    POSTGRES_PORT=(str, ""),
    DB_CONN_MAX_AGE=(int, 60),
    DB_SSLMODE=(str, "prefer"),
    DB_POOL_ENABLE=(bool, False),
    DB_CONN_HEALTH_CHECKS=(bool, True),
    DB_POOL_MIN_SIZE=(int, 2),
    DB_POOL_MAX_SIZE=(int, 8),
    DB_POOL_TIMEOUT=(float, 10.0),
)

# Read environment variables from .env file
environ.Env.read_env(BASE_DIR / ".env")

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = env("SECRET_KEY")

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = env("DEBUG")

ALLOWED_HOSTS = env("ALLOWED_HOSTS")


# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third party apps
    "corsheaders",
    "drf_spectacular",
    "drf_spectacular_sidecar",
    # Local apps
    "apps.core",
    "apps.accounts",
    "apps.customers",
    "apps.employees",
    "apps.vehicles",
    "apps.tickets",
    "apps.parking",
    "apps.content",
    "apps.audit",
    "apps.reports",
    "apps.wallet",
    "apps.payments",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.accounts.middleware.PersistentRememberMeMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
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


# Database
# https://docs.djangoproject.com/en/6.1/ref/settings/#databases

DB_POOL_ENABLE = env("DB_POOL_ENABLE")
DB_CONN_HEALTH_CHECKS = env("DB_CONN_HEALTH_CHECKS")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("POSTGRES_DB"),
        "USER": env("POSTGRES_USER"),
        "PASSWORD": env("POSTGRES_PASSWORD"),
        "HOST": env("POSTGRES_HOST"),
        "PORT": env("POSTGRES_PORT"),
        "CONN_MAX_AGE": 0 if DB_POOL_ENABLE else env("DB_CONN_MAX_AGE"),
        "CONN_HEALTH_CHECKS": DB_CONN_HEALTH_CHECKS,
        "OPTIONS": {
            "sslmode": env("DB_SSLMODE"),
            **(
                {
                    "pool": {
                        "min_size": env("DB_POOL_MIN_SIZE"),
                        "max_size": env("DB_POOL_MAX_SIZE"),
                        "timeout": env("DB_POOL_TIMEOUT"),
                    }
                }
                if DB_POOL_ENABLE
                else {}
            ),
        },
    }
}


# Password validation
# https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Password hashers
# https://docs.djangoproject.com/en/6.1/topics/auth/passwords/#how-django-stores-passwords
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher",
]


# Internationalization
# https://docs.djangoproject.com/en/6.1/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.1/howto/static-files/

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# ==============================================================================
# Parking Domain & Storage Settings (ADR-0010: Cloudinary Exclusive)
# ==============================================================================
CLOUDINARY_CLOUD_NAME: str = env.str("CLOUDINARY_CLOUD_NAME", default="").strip()
CLOUDINARY_API_KEY: str = env.str("CLOUDINARY_API_KEY", default="").strip()
CLOUDINARY_API_SECRET: str = env.str("CLOUDINARY_API_SECRET", default="").strip()


def validate_cloudinary_credentials(
    cloud_name: str, api_key: str, api_secret: str
) -> None:
    """Fail fast when a required Cloudinary variable is empty.

    Raises ImproperlyConfigured naming ONLY the missing variable names so that no
    secret value can leak through the exception message.
    """
    missing_vars: list[str] = []
    if not cloud_name:
        missing_vars.append("CLOUDINARY_CLOUD_NAME")
    if not api_key:
        missing_vars.append("CLOUDINARY_API_KEY")
    if not api_secret:
        missing_vars.append("CLOUDINARY_API_SECRET")
    if missing_vars:
        raise ImproperlyConfigured(
            f"Missing required Cloudinary environment variables: {', '.join(missing_vars)}."
        )


def configure_cloudinary_sdk(cloud_name: str, api_key: str, api_secret: str) -> None:
    """Configure the Cloudinary SDK in one place (always over HTTPS)."""
    import cloudinary

    cloudinary.config(
        cloud_name=cloud_name,
        api_key=api_key,
        api_secret=api_secret,
        secure=True,
    )


# MAX_IMAGE_SIZE_MB: Maximum allowed scan image file size in Megabytes.
# Safe range: 1 to 50 MB (Default: 5 MB).
MAX_IMAGE_SIZE_MB: int = env.int("MAX_IMAGE_SIZE_MB", default=5)

# PARKING_HOURLY_RATE_VND: Standard hourly parking tariff for ad-hoc customers.
# Safe range: >= 1000.00 VND (Default: 10000.00 VND).
PARKING_HOURLY_RATE_VND: Decimal = Decimal(
    env.str("PARKING_HOURLY_RATE_VND", default="10000.00")
)

# PARKING_OCR_ENGINE: Backend license plate recognition engine.
# Permitted: "fast_alpr", "dual_ensemble", "dummy" (test environment only).
PARKING_OCR_ENGINE: str = env.str("PARKING_OCR_ENGINE", default="fast_alpr")
if PARKING_OCR_ENGINE == "dummy":
    import os

    from django.core.exceptions import ImproperlyConfigured

    current_settings = os.environ.get("DJANGO_SETTINGS_MODULE", "")
    if current_settings and current_settings != "config.settings.test":
        raise ImproperlyConfigured(
            "PARKING_OCR_ENGINE='dummy' is only permitted under 'config.settings.test'. "
            f"Current DJANGO_SETTINGS_MODULE is '{current_settings}'."
        )

# ==============================================================================
# OCR Accuracy & Review Policy Calibration Settings (J3, J6)
# ==============================================================================
# PARKING_OCR_AUTO_CONFIDENCE_THRESHOLD: Minimum character confidence (%) required
# for automated approval (AUTO). Calibrated to 90.0% to reject Row 0 (min_conf 88.50%),
# achieving wrong-in-AUTO 0.99% <= 1.0% and AUTO coverage 93.79% >= 90.0% on 322 dataset.
# Safe range: 80.0% to 99.0% (Default: 90.0%).
PARKING_OCR_AUTO_CONFIDENCE_THRESHOLD: float = env.float(
    "PARKING_OCR_AUTO_CONFIDENCE_THRESHOLD", default=90.0
)

# PARKING_OCR_ADAPTIVE_ENSEMBLE: When True, bypasses Model 2 (Mobile-ViT-v2) if
# Model 1 (CCT-xs-v2) achieves high confidence, reducing inference CPU by ~50%.
# Safe range: True or False (Default: True).
PARKING_OCR_ADAPTIVE_ENSEMBLE: bool = env.bool(
    "PARKING_OCR_ADAPTIVE_ENSEMBLE", default=True
)

# PARKING_OCR_ADAPTIVE_THRESHOLD: Minimum per-character confidence (%) required
# on Model 1 to trigger adaptive single-pass bypass.
# Safe range: 85.0% to 99.0% (Default: 94.0%).
PARKING_OCR_ADAPTIVE_THRESHOLD: float = env.float(
    "PARKING_OCR_ADAPTIVE_THRESHOLD", default=94.0
)

# PARKING_OCR_LEADING_CHAR_THRESHOLD: Minimum confidence (%) for leading province
# character required on Model 1 to trigger adaptive single-pass bypass.
# Safe range: 90.0% to 99.9% (Default: 99.2%).
PARKING_OCR_LEADING_CHAR_THRESHOLD: float = env.float(
    "PARKING_OCR_LEADING_CHAR_THRESHOLD", default=99.2
)

# PARKING_OCR_ADAPTIVE_AVG_THRESHOLD: Minimum average character confidence (%)
# required on Model 1 for adaptive single-pass bypass.
# Safe range: 85.0% to 99.0% (Default: 96.0%).
PARKING_OCR_ADAPTIVE_AVG_THRESHOLD: float = env.float(
    "PARKING_OCR_ADAPTIVE_AVG_THRESHOLD", default=96.0
)

# PARKING_OCR_CROP_MARGIN: Margin pixels added around bounding box prior to OCR.
# Safe range: 0 to 20 pixels (Default: 4).
PARKING_OCR_CROP_MARGIN: int = env.int("PARKING_OCR_CROP_MARGIN", default=4)

# ==============================================================================
# Review Policy Secondary Signal Thresholds (H7, J6)
# ==============================================================================
# PARKING_REVIEW_DETECTOR_CONF_THRESHOLD: Detector box confidence (%) threshold.
# Below this threshold, review reason LOW_DETECTION_CONFIDENCE is triggered.
# Safe range: 50.0% to 95.0% (Default: 80.0%).
PARKING_REVIEW_DETECTOR_CONF_THRESHOLD: float = env.float(
    "PARKING_REVIEW_DETECTOR_CONF_THRESHOLD", default=80.0
)

# PARKING_REVIEW_MIN_ASPECT_RATIO: Bounding box width/height ratio minimum.
# Below this threshold, review reason IRREGULAR_ASPECT_RATIO is triggered.
# Safe range: 1.0 to 2.0 (Default: 1.3).
PARKING_REVIEW_MIN_ASPECT_RATIO: float = env.float(
    "PARKING_REVIEW_MIN_ASPECT_RATIO", default=1.3
)

# PARKING_REVIEW_MAX_ASPECT_RATIO: Bounding box width/height ratio maximum.
# Above this threshold, review reason IRREGULAR_ASPECT_RATIO is triggered.
# Safe range: 4.0 to 10.0 (Default: 6.0).
PARKING_REVIEW_MAX_ASPECT_RATIO: float = env.float(
    "PARKING_REVIEW_MAX_ASPECT_RATIO", default=6.0
)

# PARKING_REVIEW_MIN_SHARPNESS: Crop image Laplacian variance sharpness threshold.
# Below this threshold, review reason LOW_IMAGE_SHARPNESS is triggered.
# Safe range: 10.0 to 100.0 (Default: 30.0).
PARKING_REVIEW_MIN_SHARPNESS: float = env.float(
    "PARKING_REVIEW_MIN_SHARPNESS", default=30.0
)

# ==============================================================================
# Concurrency & Backpressure Settings (H3, J2)
# ==============================================================================
# Invariant: GUNICORN_THREADS (6) > PARKING_OCR_CONCURRENCY_LIMIT (4)  # noqa: ERA001
PARKING_OCR_CONCURRENCY_LIMIT: int = env.int("PARKING_OCR_CONCURRENCY_LIMIT", default=4)
PARKING_OCR_QUEUE_TIMEOUT: float = env.float("PARKING_OCR_QUEUE_TIMEOUT", default=2.0)
PARKING_OCR_RETRY_AFTER: int = env.int("PARKING_OCR_RETRY_AFTER", default=3)

# ==============================================================================
# ONNX Runtime Execution Settings (H4, H8a, J6)
# ==============================================================================
ONNX_INTRA_OP_THREADS: int = env.int("ONNX_INTRA_OP_THREADS", default=1)
ONNX_INTER_OP_THREADS: int = env.int("ONNX_INTER_OP_THREADS", default=1)
ONNX_ALLOW_SPINNING: bool = env.bool("ONNX_ALLOW_SPINNING", default=False)
PARKING_OCR_MODELS_DIR: str = env.str(
    "PARKING_OCR_MODELS_DIR",
    default=env.str("OCR_MODELS_DIR", default="/app/models/ocr"),
)
OCR_MODELS_DIR: str = PARKING_OCR_MODELS_DIR


def get_validated_ocr_models_dir(
    configured_path: str | Path | None = None,
) -> Path:
    """
    Validates and resolves the baked ONNX models directory (Standard 4 & H4d).
    Raises FileNotFoundError with an actionable diagnostic message if the directory does not exist.
    """
    target = Path(configured_path or PARKING_OCR_MODELS_DIR)
    if not target.is_dir():
        raise FileNotFoundError(
            f"OCR models directory '{target}' does not exist or is not a directory. "
            "Please configure PARKING_OCR_MODELS_DIR to point to valid ONNX model files."
        )
    return target


# ==============================================================================
# Observability & Log Privacy Mode (Rule 07, J9)
# ==============================================================================
PARKING_LOG_PRIVACY_MODE: bool = env.bool(
    "PARKING_LOG_PRIVACY_MODE",
    default=env.bool("PARKING_LOG_MASK_PLATES", default=True),
)
PARKING_LOG_MASK_PLATES: bool = PARKING_LOG_PRIVACY_MODE

# Default primary key field type
# https://docs.djangoproject.com/en/6.1/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Custom user model
AUTH_USER_MODEL = "accounts.Account"

# Silenced system checks for unmanaged models & partial unique index auth
SILENCED_SYSTEM_CHECKS = ["auth.W004", "fields.W342"]

# Django REST Framework settings
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PAGINATION_CLASS": "apps.core.pagination.StandardResultsSetPagination",
    "PAGE_SIZE": 20,
    "EXCEPTION_HANDLER": "apps.core.exceptions.custom_exception_handler",
}

# drf-spectacular settings
SPECTACULAR_SETTINGS = {
    "TITLE": "Parking Management API",
    "DESCRIPTION": (
        "Backend REST API for Car Parking Lot Management System per SRS 4.5.1 and ADR-0004.\n\n"
        "### Hướng dẫn xác thực & CSRF Token trong Swagger UI\n"
        "Trình duyệt không cho phép Swagger UI thiết lập thủ công cookie `sessionid` (HttpOnly), "
        "do đó phiên làm việc được thiết lập tự động bằng cách gọi `POST /api/v1/auth/login/` ngay trên "
        "giao diện Swagger UI (Swagger UI đã kích hoạt `withCredentials: True` để tự động gửi kèm cookie). "
        "Chỉ cần dán mã CSRF token vào hộp thoại **Authorize**:\n"
        "1. Gọi `GET /api/v1/auth/csrf/` để nhận và thiết lập cookie `csrftoken`.\n"
        "2. Sao chép giá trị cookie `csrftoken` từ phản hồi hoặc trình duyệt.\n"
        "3. Nhấn nút **Authorize** ở góc trên Swagger UI, nhập token vào trường `csrfAuth` (`X-CSRFToken`) rồi bấm Authorize.\n"
        "4. Gọi `POST /api/v1/auth/login/` với thông tin đăng nhập để xác thực và tự động nhận cookie `sessionid`.\n"
        "5. Thực hiện các API nghiệp vụ: các thao tác đọc (GET) chỉ cần cookie phiên; các thao tác thay đổi dữ liệu (POST, PUT, PATCH, DELETE) yêu cầu đồng thời cookie phiên và header `X-CSRFToken`.\n\n"
        "### Authentication & CSRF Protection\n"
        "- This API uses **SessionAuthentication** (`sessionid` cookie).\n"
        "- All unsafe HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`) require the **`X-CSRFToken`** header "
        "matching the value of the `csrftoken` cookie.\n"
        "- When executing 'Try it out' in Swagger UI with session authentication, ensure you pass the "
        "`X-CSRFToken` header or mint an authenticated session as documented in `README.md`.\n\n"
        "### Error Envelope\n"
        "- All error responses follow the standard envelope format: `{'code': '...', 'message': '...', 'details': {...}}`."
    ),
    "VERSION": "v2.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SWAGGER_UI_SETTINGS": {
        "deepLinking": True,
        "persistAuthorization": True,
        "withCredentials": True,
    },
    "SWAGGER_UI_DIST": "SIDECAR",
    "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
    "REDOC_DIST": "SIDECAR",
    "APPEND_COMPONENTS": {
        "securitySchemes": {
            "csrfAuth": {
                "type": "apiKey",
                "in": "header",
                "name": "X-CSRFToken",
                "description": (
                    "Mã CSRF token lấy từ cookie `csrftoken` (sau khi gọi `GET /api/v1/auth/csrf/`). "
                    "Bắt buộc truyền trong header cho các phương thức thay đổi dữ liệu (POST, PUT, PATCH, DELETE)."
                ),
            }
        }
    },
    "SECURITY": [
        {"cookieAuth": [], "csrfAuth": []},
    ],
    "POSTPROCESSING_HOOKS": [
        "drf_spectacular.hooks.postprocess_schema_enums",
        "apps.core.openapi.postprocess_schema_descriptions",
        "apps.payments.openapi.postprocess_vnpay_public_security",
    ],
    "ENUM_NAME_OVERRIDES": {
        "RecognitionSourceEnum": "apps.parking.models.VehicleEntryExitLog.RECOGNITION_SOURCE_CHOICES",
        "VehicleEntryExitReviewStatusEnum": "apps.parking.models.VehicleEntryExitLog.REVIEW_STATUS_CHOICES",
        "PlateScanReviewStatusEnum": "apps.parking.enums.ReviewStatus.CHOICES",
        "ReviewReasonEnum": "apps.parking.enums.ReviewReasonCode.CHOICES",
        "ParkingSlotStatusEnum": "apps.parking.models.ParkingSlot.STATUS_CHOICES",
        "ParkingSlotKindEnum": "apps.parking.models.ParkingSlot.KIND_CHOICES",
        "WalletStatusEnum": "apps.wallet.models.Wallet.STATUS_CHOICES",
        "VnpayTopupStatusEnum": "apps.payments.serializers.vnpay.VNPAY_TOPUP_STATUS_CHOICES",
    },
}

# Logging configuration
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "root": {
        "handlers": ["console"],
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "apps.parking": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

# ==============================================================================
# CORS & CSRF Settings (Rule 07, ADR-0004, TL-52, TL-53)
# ==============================================================================
CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS", default=[])
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_ALL_ORIGINS = False
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])
CSRF_COOKIE_HTTPONLY = False
CSRF_FAILURE_VIEW = "apps.accounts.views.csrf.custom_csrf_failure_view"


# ==============================================================================
# Session & Cookie Security (Rule 07, ADR-0004, TL-53)
# ==============================================================================
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = env.int("SESSION_COOKIE_AGE", default=43200)

# ==============================================================================
# Persistent Remember-Me Token Settings (OQ-87, ADR-0004, TL-53)
# ==============================================================================
REMEMBER_COOKIE_NAME = "parking_remember_token"
REMEMBER_ROTATION_GRACE_SECONDS = env.int("REMEMBER_ROTATION_GRACE_SECONDS", default=30)
REMEMBER_TOKEN_LIFETIME_DAYS = env.int("REMEMBER_TOKEN_LIFETIME_DAYS", default=30)
REMEMBER_MAX_TOKENS_PER_ACCOUNT = env.int("REMEMBER_MAX_TOKENS_PER_ACCOUNT", default=10)

# ==============================================================================
# Authentication Throttle Limits (ADR-0004, TL-53)
# ==============================================================================
AUTH_THROTTLE_PAIR_LIMIT = env.int("AUTH_THROTTLE_PAIR_LIMIT", default=5)
AUTH_THROTTLE_IDENTIFIER_LIMIT = env.int("AUTH_THROTTLE_IDENTIFIER_LIMIT", default=20)
AUTH_THROTTLE_IP_LIMIT = env.int("AUTH_THROTTLE_IP_LIMIT", default=30)
AUTH_THROTTLE_WINDOW_SECONDS = env.int("AUTH_THROTTLE_WINDOW_SECONDS", default=900)

# ==============================================================================
# Password Reset Token & Throttling Settings (OQ-84, TL-36, REQ-4.1-F04)
# ==============================================================================
PASSWORD_RESET_TOKEN_LIFETIME_MINUTES = env.int(
    "PASSWORD_RESET_TOKEN_LIFETIME_MINUTES", default=15
)
PASSWORD_RESET_EMAIL_THROTTLE_LIMIT = env.int(
    "PASSWORD_RESET_EMAIL_THROTTLE_LIMIT", default=3
)
PASSWORD_RESET_IP_THROTTLE_LIMIT = env.int(
    "PASSWORD_RESET_IP_THROTTLE_LIMIT", default=10
)
PASSWORD_RESET_THROTTLE_WINDOW_SECONDS = env.int(
    "PASSWORD_RESET_THROTTLE_WINDOW_SECONDS", default=3600
)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="no-reply@parking.com")

# ==============================================================================
# SMS & OTP Settings (TL-01, OQ-03)
# ==============================================================================
SMS_BACKEND = env("SMS_BACKEND", default="apps.accounts.services.sms.ConsoleSMSBackend")
SMS_OTP_LIFETIME_SECONDS = env.int("SMS_OTP_LIFETIME_SECONDS", default=300)
SMS_OTP_COOLDOWN_SECONDS = env.int("SMS_OTP_COOLDOWN_SECONDS", default=60)
SMS_OTP_PHONE_THROTTLE_LIMIT = env.int("SMS_OTP_PHONE_THROTTLE_LIMIT", default=3)
SMS_OTP_IP_THROTTLE_LIMIT = env.int("SMS_OTP_IP_THROTTLE_LIMIT", default=10)
SMS_OTP_THROTTLE_WINDOW_SECONDS = env.int(
    "SMS_OTP_THROTTLE_WINDOW_SECONDS", default=3600
)
SMS_OTP_MAX_ATTEMPTS = env.int("SMS_OTP_MAX_ATTEMPTS", default=5)
# SMS_OTP_TEST_DOUBLE_ENABLED: Explicit switch allowing fixed "123456" OTP when DEBUG=True
# and Firebase is unconfigured. Never enable in production.
SMS_OTP_TEST_DOUBLE_ENABLED: bool = env.bool(
    "SMS_OTP_TEST_DOUBLE_ENABLED", default=False
)

# Vonage SMS Configuration
VONAGE_API_KEY = env("VONAGE_API_KEY", default="")
VONAGE_API_SECRET = env("VONAGE_API_SECRET", default="")
VONAGE_FROM = env("VONAGE_FROM", default="Vonage APIs")

# Firebase Phone Authentication Configuration
FIREBASE_API_KEY = env("FIREBASE_API_KEY", default="")
FIREBASE_PROJECT_ID = env("FIREBASE_PROJECT_ID", default="")

# DRF Proxy Configuration
NUM_PROXIES = env.int("NUM_PROXIES", default=0)

# ==============================================================================
# Gate Worker Process Settings (ADR-0011, TL-66 to TL-77)
# ==============================================================================
# GATE_WORKER_STREAMS: JSON dictionary mapping gate code to camera stream URL
# (HTTP MJPEG or RTSP). Stream URLs are NEVER stored in DB or logged.
GATE_WORKER_STREAMS: str = env.str("GATE_WORKER_STREAMS", default="{}")

# GATE_WORKER_COOLDOWN_SECONDS: Cooldown interval per (gate_id, normalized_plate)
# to prevent duplicate automated event spam while vehicle is stationary. (Default: 30s).
GATE_WORKER_COOLDOWN_SECONDS: int = env.int("GATE_WORKER_COOLDOWN_SECONDS", default=30)

# GATE_WORKER_MAX_OCR_RATE_FPS: Maximum OCR inferences per second per camera stream.
# (Default: 2.0 fps).
GATE_WORKER_MAX_OCR_RATE_FPS: float = env.float(
    "GATE_WORKER_MAX_OCR_RATE_FPS", default=2.0
)

# GATE_WORKER_MOTION_MAD_THRESHOLD: Mean Absolute Difference (MAD) pixel threshold
# on 64x64 downscaled thumbnail to trigger OCR inference. (Default: 5.0).
GATE_WORKER_MOTION_MAD_THRESHOLD: float = env.float(
    "GATE_WORKER_MOTION_MAD_THRESHOLD", default=5.0
)

# GATE_WORKER_CONCURRENCY_LIMIT: Maximum concurrent OCR inferences across all streams
# per worker process. (Default: 4).
GATE_WORKER_CONCURRENCY_LIMIT: int = env.int("GATE_WORKER_CONCURRENCY_LIMIT", default=4)

# GATE_WORKER_CONFIG_REFRESH_INTERVAL: Periodic interval (seconds) to refresh
# dynamic gate configurations (is_active, is_auto_scan, direction) from DB.
GATE_WORKER_CONFIG_REFRESH_INTERVAL: float = env.float(
    "GATE_WORKER_CONFIG_REFRESH_INTERVAL", default=10.0
)

# GATE_LAST_EVENT_WINDOW_HOURS: Cửa sổ thời gian (giờ) giới hạn truy vấn DISTINCT ON
# trong get_latest_gate_activity_logs_map để duy trì O(1) < 2ms latency. (Default: 24h).
GATE_LAST_EVENT_WINDOW_HOURS: int = env.int("GATE_LAST_EVENT_WINDOW_HOURS", default=24)

# GATE_WORKER_PENDING_MINUTES: Maximum duration (minutes) a gate worker keeps an
# insufficient-wallet vehicle in pending exit re-evaluation state (D8). (Default: 15m).
GATE_WORKER_PENDING_MINUTES: int = env.int("GATE_WORKER_PENDING_MINUTES", default=15)

# GATE_WORKER_PENDING_RECHECK_SECONDS: Interval (seconds) between wallet balance
# re-evaluations for pending exit sessions (D8). (Default: 5.0s).
GATE_WORKER_PENDING_RECHECK_SECONDS: float = env.float(
    "GATE_WORKER_PENDING_RECHECK_SECONDS", default=5.0
)

# GATE_WORKER_PENDING_SEEN_SECONDS: Maximum age (seconds) since last plate sighting
# during which a pending vehicle is considered "still seen" for re-check/action (D1). (Default: 20s).
GATE_WORKER_PENDING_SEEN_SECONDS: int = env.int(
    "GATE_WORKER_PENDING_SEEN_SECONDS", default=20
)

# ==============================================================================
# Customer Prepaid Wallet Settings (ADR-0012, TL-100)
# ==============================================================================
# WALLET_SIMULATED_TOPUP_ENABLED: Controls whether simulated VietQR top-ups are accepted.
# Must remain False in production; enabled explicitly in local and test settings.
WALLET_SIMULATED_TOPUP_ENABLED: bool = env.bool(
    "WALLET_SIMULATED_TOPUP_ENABLED", default=False
)

# ==============================================================================
# VNPAY Sandbox Wallet Top-Up Settings (ADR-0013, TL-104)
# ==============================================================================
VNPAY_TMN_CODE: str = env.str("VNPAY_TMN_CODE", default="")
VNPAY_HASH_SECRET: str = env.str("VNPAY_HASH_SECRET", default="")
VNPAY_PAYMENT_URL: str = env.str(
    "VNPAY_PAYMENT_URL",
    default="https://sandbox.vnpayment.vn/paymentv2/vpcpay.html",
)
VNPAY_RETURN_URL: str = env.str("VNPAY_RETURN_URL", default="")
VNPAY_FRONTEND_RESULT_URL: str = env.str("VNPAY_FRONTEND_RESULT_URL", default="")
VNPAY_TOPUP_MIN: int = env.int("VNPAY_TOPUP_MIN", default=10000)
VNPAY_TOPUP_MAX: int = env.int("VNPAY_TOPUP_MAX", default=50000000)
VNPAY_TIMEOUT_MINUTES: int = env.int("VNPAY_TIMEOUT_MINUTES", default=15)
VNPAY_ALLOW_SANDBOX_IN_PRODUCTION: bool = env.bool(
    "VNPAY_ALLOW_SANDBOX_IN_PRODUCTION", default=False
)
