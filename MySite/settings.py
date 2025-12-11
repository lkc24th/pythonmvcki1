import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-your-secret-key-change-in-production'
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'unfold',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'main',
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

ROOT_URLCONF = 'MySite.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'MySite.wsgi.application'

# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.sqlite3',
#         'NAME': BASE_DIR / 'db.sqlite3',
#     }
# }

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'shop',  # Thay bằng tên cơ sở dữ liệu MySQL của bạn
        'USER': 'root',        # Thay bằng tên người dùng MySQL của bạn
        'PASSWORD': '123456', # Thay bằng mật khẩu người dùng MySQL của bạn
        'HOST': 'localhost',      # Thay bằng địa chỉ host (ví dụ: '127.0.0.1' hoặc IP máy chủ DB)
        'PORT': '3306',           # Thay bằng cổng MySQL của bạn (3306 là mặc định)
        # Các tùy chọn khác (Charset, v.v.):
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            'charset': 'utf8mb4', # Khuyến nghị sử dụng utf8mb4
        }
    }
}

LANGUAGE_CODE = 'vi-vn'
TIME_ZONE = 'Asia/Ho_Chi_Minh'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / "static",
    BASE_DIR / "main" / "assets",  # Thêm thư mục assets chứa ảnh sản phẩm
]

# Media files (user uploads)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Auth settings
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'
LOGIN_URL = '/accounts/login/'

# Unfold Admin Configuration
from django.templatetags.static import static
from django.urls import reverse_lazy

UNFOLD = {
    "SITE_TITLE": "MyBooks Admin",
    "SITE_HEADER": "MyBooks",
    "SITE_SYMBOL": "book",  # Material icon
    "SITE_FAVICONS": [],
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "ENVIRONMENT": "main.admin.environment_callback",
    "COLORS": {
        "font": {
            "subtle-light": "107 114 128",  # gray-500
            "subtle-dark": "156 163 175",   # gray-400
            "default-light": "17 24 39",    # gray-900
            "default-dark": "243 244 246",  # gray-100
            "important-light": "5 150 105", # emerald-600
            "important-dark": "16 185 129", # emerald-500
        },
        "primary": {
            "50": "240 253 244",   # green-50
            "100": "220 252 231",  # green-100
            "200": "187 247 208",  # green-200
            "300": "134 239 172",  # green-300
            "400": "74 222 128",   # green-400
            "500": "34 197 94",    # green-500
            "600": "22 163 74",    # green-600  - primary
            "700": "21 128 61",    # green-700
            "800": "22 101 52",    # green-800
            "900": "20 83 45",     # green-900
            "950": "5 46 22",      # green-950
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": "Quản lý cửa hàng",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Dashboard",
                        "icon": "dashboard",
                        "link": reverse_lazy("admin:index"),
                    },
                    {
                        "title": "Sản phẩm",
                        "icon": "inventory_2",
                        "link": reverse_lazy("admin:main_product_changelist"),
                    },
                    {
                        "title": "Danh mục",
                        "icon": "category",
                        "link": reverse_lazy("admin:main_category_changelist"),
                    },
                    {
                        "title": "Đơn hàng",
                        "icon": "shopping_cart",
                        "link": reverse_lazy("admin:main_order_changelist"),
                    },
                ],
            },
            {
                "title": "Người dùng",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Khách hàng",
                        "icon": "people",
                        "link": reverse_lazy("admin:main_user_changelist"),
                    },
                    {
                        "title": "Tài khoản Admin",
                        "icon": "admin_panel_settings",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                    },
                ],
            },
            {
                "title": "Trang web",
                "separator": True,
                "items": [
                    {
                        "title": "Xem trang chủ",
                        "icon": "home",
                        "link": "/",
                    },
                ],
            },
        ],
    },
    "TABS": [
        {
            "models": ["main.product"],
            "items": [
                {
                    "title": "Tất cả sản phẩm",
                    "link": reverse_lazy("admin:main_product_changelist"),
                },
            ],
        },
    ],
}
