# DRF-SHOP

**بک‌اند فروشگاه آنلاین با Django و Django REST Framework**

DRF-SHOP یک بک‌اند ماژولار و API-محور برای فروشگاه آنلاین است که با Django 6 و Django REST Framework توسعه یافته است. این پروژه امکاناتی مانند احراز هویت با OTP و JWT، مدیریت کاتالوگ محصولات، ثبت سفارش، مدیریت موجودی، نظرات کاربران، تیکت‌های پشتیبانی و پنل مدیریت جنگو را فراهم می‌کند.

> این پروژه یک بک‌اند REST API است و فرانت‌اند SPA ندارد. تنها رابط‌های HTML موجود، صفحهٔ ورود OTP کارکنان برای پنل ادمین و قالب ایمیل OTP هستند.

DEMO : https://drf-shop-api.onrender.com

## ویژگی‌های کلیدی

### حساب کاربری و احراز هویت

- مدل کاربر سفارشی (`accounts.User`) با ورود بر اساس شماره تلفن؛ ایمیل اختیاری و یکتا.
- ثبت‌نام/ورود با OTP شش‌رقمی؛ اعتبار ۲ دقیقه و حداکثر ۳ تلاش.
- ارسال OTP از طریق ایمیل با Resend و قالب `django-mail-templated`.
- صدور و تازه‌سازی توکن‌های JWT (`access` و `refresh`) و احراز هویت با هدر `Authorization: Bearer <token>`.
- پروفایل کاربر (`Profile`) به‌صورت خودکار با سیگنال ساخته می‌شود و امکان ویرایش `email` و `full_name` وجود دارد.
- مدیریت آدرس‌های کاربر (`AddressUser`) به‌صورت CRUD و محدود به مالک.
- صفحهٔ ورود OTP کارکنان در `/accounts/login/` برای ورود به پنل ادمین با شماره تلفن یا ایمیل.

### فروشگاه

- دسته‌بندی (`Category`) و محصول (`Product`) با توضیحات HTML (TinyMCE)، تصویر اصلی، گالری تصاویر، مشخصات فنی، قیمت، درصد تخفیف، موجودی، برچسب (`Special` / `Best-Seller`) و اسلاگ خودکار.
- API فهرست و جزئیات محصولات با فیلتر دسته‌بندی و برچسب، جست‌وجو، مرتب‌سازی و صفحه‌بندی.
- نمایش محصولات مرتبط در جزئیات محصول (هم‌دسته، بدون خود محصول، حداکثر ۱۰ مورد).
- ثبت نظر و امتیاز (۱ تا ۵) توسط کاربران احراز هویت‌شده و نمایش نظرات در جزئیات محصول.
- پیشنهاد ویژه (`SpecialSuggestion`) با بازهٔ زمانی، وضعیت فعال و زمان باقی‌مانده.

### سفارش‌ها

- ایجاد سفارش با چند آیتم، اعتبارسنجی موجودی (شامل جمع مقادیر تکراری یک محصول)، محاسبهٔ خودکار مبلغ کل و اعمال قیمت تخفیف‌خورده.
- کاهش خودکار موجودی محصول هنگام ایجاد آیتم سفارش با سیگنال `post_save`.
- وضعیت‌های سفارش: `Pending`، `Payed` و `Sent` همراه با ثبت زمان پرداخت و ارسال.
- مشاهدهٔ فهرست و جزئیات سفارش‌های خود کاربر.

### پشتیبانی

- ایجاد، مشاهدهٔ فهرست و جزئیات تیکت‌های کاربر با شناسهٔ یکتای هفت‌رقمی.
- اولویت‌ها (`Low`، `Medium`، `High`)، وضعیت (`Open`، `Close`) و مرحله (`Pending`، `Processing`، `Answered`).
- امکان پاسخ به تیکت با پیوست فایل؛ پاسخ‌ها فقط برای مالک تیکت قابل ثبت هستند.
- به‌روزرسانی خودکار مرحلهٔ تیکت با سیگنال: پاسخ کاربر `Pending` و پاسخ سیستمی `Answered`.

### پنل مدیریت و مستندات

- پنل ادمین جنگو با ثبت مدل‌های اصلی و اینلاین‌های کاربردی (گالری، مشخصات، نظرات، آیتم‌های سفارش، پاسخ‌های تیکت، پروفایل و آدرس‌ها).
- مستندات تعاملی API با Swagger در `/swagger/` و Redoc در `/redoc/`.
- پشتیبانی از CORS، فایل‌های استاتیک با WhiteNoise و ذخیره‌سازی اختیاری رسانه در Cloudinary.

## پشتهٔ فناوری

### بک‌اند

- Python (تصویر Docker: `python:3.13-slim`)
- Django `6.0.5`
- Django REST Framework `3.17.1`
- `djangorestframework-simplejwt` `5.5.1` برای JWT
- `django-filter` `25.2` برای فیلترگذاری
- `drf-yasg` `1.21.15` برای Swagger/Redoc
- `django-tinymce` `5.0.0` برای فیلدهای HTML
- `django-cors-headers` `4.9.0`
- `django-anymail` `15.3` و `django-mail-templated` `2.6.5` برای ایمیل
- `Pillow` `12.2.0` برای تصاویر
- `django-cloudinary-storage` `0.3.0` و `cloudinary` `1.47.0` (اختیاری)
- `dj-database-url` `3.1.2` و `psycopg2-binary` `2.9.13`
- `whitenoise` `6.12.0` و `gunicorn` `27.0.1`

### پایگاه داده

- پیش‌فرض: SQLite (`core/db.sqlite3`)
- قابل تغییر با `DATABASE_URL`؛ درایور PostgreSQL (`psycopg2-binary`) نصب شده است.
- پیکربندی MySQL در `settings.py` به‌صورت کامنت وجود دارد و فعال نیست.

### فرانت‌اند

- فرانت‌اند SPA وجود ندارد.
- صفحهٔ ورود کارکنان با قالب‌های Django و Bootstrap 6 (CDN)، Bootstrap Icons و jQuery 4 ساخته شده است.
- قالب ایمیل OTP در `core/templates/emails/otp_verification.tpl` قرار دارد.

### تست و ابزار توسعه

- `pytest` `9.1.1`، `pytest-django` `4.13.0`، `pytest-cov` `7.1.0` و `coverage` `7.18.0`
- Docker و Docker Compose

## ساختار پروژه

```text
drf_shop/
├── core/
│   ├── manage.py
│   ├── pytest.ini
│   ├── conftest.py
│   ├── requirements.txt          # فهرست محدودتر وابستگی‌ها
│   ├── core/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   ├── accounts/
│   │   ├── models.py
│   │   ├── admin.py
│   │   ├── signals.py
│   │   ├── urls.py
│   │   ├── views.py
│   │   ├── api/
│   │   │   ├── utils.py
│   │   │   └── v1/
│   │   │       ├── permissions.py
│   │   │       ├── serializers.py
│   │   │       ├── urls.py
│   │   │       └── views.py
│   │   ├── services/
│   │   │   ├── Email.py
│   │   │   ├── OTP.py
│   │   │   └── SMS.py
│   │   ├── migrations/
│   │   └── tests/
│   ├── shop/
│   │   ├── models.py
│   │   ├── admin.py
│   │   ├── api/v1/
│   │   │   ├── filters.py
│   │   │   ├── paginations.py
│   │   │   ├── permissions.py
│   │   │   ├── serializers.py
│   │   │   ├── urls.py
│   │   │   └── views.py
│   │   ├── migrations/
│   │   └── tests/
│   ├── payment/
│   │   ├── models.py
│   │   ├── signals.py
│   │   ├── admin.py
│   │   ├── api/v1/
│   │   │   ├── serializers.py
│   │   │   ├── urls.py
│   │   │   └── views.py
│   │   ├── migrations/
│   │   └── tests/
│   ├── tickets/
│   │   ├── models.py
│   │   ├── signals.py
│   │   ├── admin.py
│   │   ├── api/v1/
│   │   │   ├── permissions.py
│   │   │   ├── serializers.py
│   │   │   ├── urls.py
│   │   │   └── views.py
│   │   ├── migrations/
│   │   └── tests/
│   ├── templates/
│   │   ├── base.html
│   │   ├── accounts/login.html
│   │   └── emails/otp_verification.tpl
│   ├── staticfiles/
│   └── media/
├── requirements.txt              # فهرست کامل وابستگی‌ها (مورد استفاده در Docker)
├── dockerfile
├── docker-compose.yml
├── LICENSE
└── README.md
```

## شروع به کار

### پیش‌نیازها

- Python سازگار با Django 6.0.5 (تصویر Docker از Python 3.13 استفاده می‌کند)
- `pip`
- Git
- یک کلید API از Resend برای ارسال ایمیل OTP (متغیرهای `RESEND_API_KEY` و `DEFAULT_FROM_EMAIL` در تنظیمات الزامی هستند)
- اختیاری: Docker و Docker Compose
- اختیاری: PostgreSQL در صورت استفاده از `DATABASE_URL`
- اختیاری: حساب Cloudinary در صورت فعال‌سازی `USE_CLOUDINARY=True`

### نصب و اجرا به‌صورت محلی

1. مخزن را کلون کنید:

```bash
git clone https://github.com/cod-F123/drf_shop.git
cd drf_shop
```

2. محیط مجازی بسازید و فعال کنید:

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
# venv\Scripts\activate
```

3. وابستگی‌ها را نصب کنید:

```bash
pip install -r requirements.txt
```

> از `requirements.txt` ریشهٔ پروژه استفاده کنید؛ فایل `core/requirements.txt` فهرست کامل وابستگی‌ها نیست.

4. فایل `.env` را در ریشهٔ پروژه بسازید. نمونهٔ حداقلی:

```env
DEBUG=True
SECRET_KEY=[Insert Configuration Here]
ALLOWED_HOSTS=127.0.0.1,localhost
CORS_ALLOWED_ORIGINS=http://localhost:5173
USE_CLOUDINARY=False
RESEND_API_KEY=[Insert Configuration Here]
DEFAULT_FROM_EMAIL=[Insert Configuration Here]
```

`DATABASE_URL` اختیاری است؛ در صورت عدم تنظیم، SQLite در `core/db.sqlite3` استفاده می‌شود.

5. مایگریشن‌ها را اجرا کنید:

```bash
python core/manage.py migrate
```

6. (اختیاری) کاربر مدیر بسازید:

```bash
python core/manage.py createsuperuser
```

نام کاربری مدیر همان شماره تلفن است، زیرا `USERNAME_FIELD` مدل کاربر روی `phone` تنظیم شده است.

7. سرور توسعه را اجرا کنید:

```bash
python core/manage.py runserver
```

سپس آدرس‌های زیر در دسترس هستند:

- API: `http://127.0.0.1:8000/`
- پنل ادمین: `http://127.0.0.1:8000/admin/`
- ورود OTP کارکنان: `http://127.0.0.1:8000/accounts/login/`
- Swagger: `http://127.0.0.1:8000/swagger/`
- Redoc: `http://127.0.0.1:8000/redoc/`

### اجرا با Docker

فایل `.env` باید در ریشهٔ پروژه وجود داشته باشد.

```bash
docker compose up --build
```

یا در نسخه‌های قدیمی‌تر:

```bash
docker-compose up --build
```

پیکربندی فعلی Docker برای توسعه است و دستور `python manage.py runserver 0.0.0.0:8000` را اجرا می‌کند. سرویس روی پورت `8000` در دسترس خواهد بود.

### اجرای تست‌ها

```bash
cd core
pytest -q
```

تست‌ها با `pytest-django` نوشته شده‌اند و تنظیمات آن‌ها در `core/pytest.ini` قرار دارد.

## نقاط پایانی API

همهٔ مسیرها نسبت به `http://127.0.0.1:8000` هستند. برای مسیرهای محافظت‌شده، هدر زیر را ارسال کنید:

```http
Authorization: Bearer <access_token>
```

### احراز هویت و حساب کاربری

| متد | مسیر | احراز هویت | توضیح |
|---|---|---|---|
| `POST` | `/accounts/api/v1/send-verify-code/` | عمومی | ارسال کد OTP با `phone` یا `email` |
| `POST` | `/accounts/api/v1/login-otp/` | عمومی | ورود با `phone`/`email` و `otp_code`؛ خروجی `access` و `refresh` |
| `POST` | `/accounts/api/v1/token/refresh/` | عمومی | دریافت توکن `access` جدید با `refresh` |
| `GET`, `PUT`, `PATCH` | `/accounts/api/v1/user/` | JWT | مشاهده یا ویرایش `email` و `full_name` کاربر جاری |
| `GET`, `POST` | `/accounts/api/v1/address/` | JWT | فهرست و ایجاد آدرس‌های کاربر |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/accounts/api/v1/address/{id}/` | JWT | مشاهده، ویرایش یا حذف آدرس مالک |
| `GET`, `POST` | `/accounts/login/` | عمومی | صفحه/اکشن ورود OTP کارکنان برای پنل ادمین |

نکته: در `send-verify-code`، شمارهٔ تلفن باید فقط شامل رقم باشد، با `09` یا `98` شروع شود و طول آن بین ۱۱ تا ۱۳ رقم باشد. ارسال OTP برای ایمیل پیاده‌سازی شده است؛ ارسال پیامک فعلاً فعال نیست.

جریان نمونهٔ ورود:

1. `POST /accounts/api/v1/send-verify-code/` با بدنهٔ `{"email": "user@example.com"}`.
2. `POST /accounts/api/v1/login-otp/` با بدنهٔ `{"email": "user@example.com", "otp_code": "123456"}`.
3. استفاده از مقدار `access` در هدر `Authorization: Bearer <access>`.

### فروشگاه

| متد | مسیر | احراز هویت | توضیح |
|---|---|---|---|
| `GET` | `/shop/api/v1/product/` | عمومی | فهرست محصولات با صفحه‌بندی |
| `GET` | `/shop/api/v1/product/{slug}/` | عمومی | جزئیات محصول، گالری، مشخصات، نظرات و محصولات مرتبط |
| `POST` | `/shop/api/v1/comment/create/` | JWT | ثبت نظر و امتیاز برای محصول |
| `GET` | `/shop/api/v1/special-suggestion/` | عمومی | دریافت پیشنهاد ویژهٔ فعال |

پارامترهای پشتیبانی‌شده در فهرست محصولات:

- `category__name`: فیلتر بر اساس نام دسته‌بندی
- `tag`: فیلتر بر اساس برچسب (`Special` یا `Best-Seller`)
- `search`: جست‌وجو در عنوان و نام دسته‌بندی
- `ordering`: مرتب‌سازی بر اساس `discount`، `price` یا `added_at` (با پیشوند `-` برای نزولی)
- `page` و `page_size`: صفحه‌بندی؛ اندازهٔ پیش‌فرض ۲۰ و حداکثر ۱۰۰۰

### سفارش‌ها

| متد | مسیر | احراز هویت | توضیح |
|---|---|---|---|
| `GET` | `/payment/api/v1/order/` | JWT | فهرست سفارش‌های کاربر جاری |
| `POST` | `/payment/api/v1/order/` | JWT | ایجاد سفارش جدید |
| `GET` | `/payment/api/v1/order/{order_id}/` | JWT | مشاهدهٔ جزئیات سفارش مالک |

نمونهٔ بدنهٔ ایجاد سفارش:

```json
{
  "items": [
    {
      "product": 1,
      "quantity": 2
    }
  ]
}
```

مبلغ کل، مبلغ هر آیتم، وضعیت سفارش و موجودی محصولات به‌صورت خودکار محاسبه/به‌روزرسانی می‌شوند. تغییر وضعیت سفارش از طریق API پشتیبانی نمی‌شود و در پنل ادمین انجام می‌گیرد.

### تیکت‌های پشتیبانی

| متد | مسیر | احراز هویت | توضیح |
|---|---|---|---|
| `GET` | `/tickets/api/v1/ticket/` | JWT | فهرست تیکت‌های کاربر جاری |
| `POST` | `/tickets/api/v1/ticket/` | JWT | ایجاد تیکت جدید |
| `GET` | `/tickets/api/v1/ticket/{ticket_id}/` | JWT | جزئیات تیکت همراه با پاسخ‌ها |
| `POST` | `/tickets/api/v1/reply-ticket/` | JWT | ثبت پاسخ برای تیکت مالک |

نمونهٔ بدنهٔ ایجاد تیکت:

```json
{
  "title": "مشکل در سفارش",
  "content": "توضیحات مشکل",
  "priority": "High"
}
```

نمونهٔ بدنهٔ پاسخ:

```json
{
  "ticket": 1,
  "content": "متن پاسخ",
  "attach": null
}
```

در این بخش، مقدار `ticket` شناسهٔ عددی تیکت (`id`) است، نه `ticket_id` هفت‌رقمی.

### مستندات و ادمین

| متد | مسیر | توضیح |
|---|---|---|
| `GET` | `/swagger/` | مستندات تعاملی Swagger |
| `GET` | `/redoc/` | مستندات Redoc |
| `GET` | `/admin/` | پنل مدیریت جنگو |
| `GET` | `/tinymce/` | مسیرهای ویرایشگر TinyMCE |

## متغیرهای محیطی (.env)

پروژه از `python-decouple` استفاده می‌کند. فایل `.env` باید در ریشهٔ پروژه قرار گیرد و در `.gitignore` نادیده گرفته شده است. در مخزن فایل `.env.example` وجود ندارد؛ آن را به‌صورت دستی ایجاد کنید.

| متغیر | الزامی | مقدار پیش‌فرض | توضیح |
|---|---|---|---|
| `SECRET_KEY` | خیر (برای تولید الزامی) | `test` | کلید محرمانهٔ Django |
| `DEBUG` | خیر | `True` | حالت دیباگ |
| `ALLOWED_HOSTS` | خیر | `*` | فهرست میزبان‌های مجاز، جداشده با کاما |
| `DATABASE_URL` | خیر | SQLite در `core/db.sqlite3` | آدرس اتصال پایگاه داده برای `dj-database-url` |
| `CORS_ALLOWED_ORIGINS` | خیر | `http://localhost:5173` | مبدأهای مجاز CORS، جداشده با کاما |
| `USE_CLOUDINARY` | خیر | `False` | فعال‌سازی ذخیره‌سازی رسانه در Cloudinary |
| `CLOUDINARY_CLOUD_NAME` | فقط اگر `USE_CLOUDINARY=True` | — | نام Cloudinary |
| `CLOUDINARY_API_KEY` | فقط اگر `USE_CLOUDINARY=True` | — | کلید API کلادینری |
| `CLOUDINARY_API_SECRET` | فقط اگر `USE_CLOUDINARY=True` | — | رمز API کلادینری |
| `RESEND_API_KEY` | بله | — | کلید API سرویس Resend برای ایمیل |
| `DEFAULT_FROM_EMAIL` | بله | — | آدرس فرستندهٔ ایمیل |

نکته: `RESEND_API_KEY` و `DEFAULT_FROM_EMAIL` در `settings.py` بدون مقدار پیش‌فرض خوانده می‌شوند؛ بنابراین حتی در محیط توسعه باید در `.env` یا متغیرهای محیطی تعریف شوند.

## نکات پیکربندی و محدودیت‌ها

- مدل کاربر سفارشی با `AUTH_USER_MODEL = 'accounts.User'` تنظیم شده و `USERNAME_FIELD` آن `phone` است.
- منطقهٔ زمانی پروژه `Asia/Tehran` و زبان پیش‌فرض `en-us` است.
- در حالت `DEBUG=False`، تنظیمات امنیتی کوکی‌ها و `SECURE_PROXY_SSL_HEADER` فعال می‌شوند و `STATIC_ROOT` روی `core/staticfiles` قرار می‌گیرد.
- ارسال OTP پیامکی پیاده‌سازی نشده است: فایل `core/accounts/services/SMS.py` خالی است و شاخهٔ `phone` در `OTPService.send_otp` کاری انجام نمی‌دهد. با این حال تولید و اعتبارسنجی کد برای شماره تلفن در مدل و سرویس وجود دارد.
- درگاه پرداخت آنلاین در پروژه وجود ندارد؛ اپ `payment` فقط سفارش، آیتم سفارش، محاسبهٔ مبلغ و وضعیت‌های سفارش را مدیریت می‌کند.
- API سفارش‌ها و تیکت‌ها فقط عملیات خواندن/ایجاد را ارائه می‌دهد؛ ویرایش و حذف از طریق پنل ادمین یا مدل‌ها انجام می‌شود.
- عنوان و توضیح Swagger در `core/core/urls.py` در حال حاضر `Blog API` / `API for Blog` است و در صورت نیاز باید به اطلاعات پروژهٔ فروشگاه تغییر کند.
- پیکربندی Docker فعلی برای توسعه است و از `runserver` استفاده می‌کند؛ برای تولید باید WSGI/ASGI مناسب (مثلاً Gunicorn) و سرور وب معکوس تنظیم شود.

## لایسنس

این پروژه تحت لایسنس **MIT** منتشر شده است. متن کامل در فایل `LICENSE` موجود است.

## مخزن

- GitHub: https://github.com/cod-F123/drf_shop
