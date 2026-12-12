# باشگاه مشتریان 🏪

یه وب‌اپلیکیشن مدیریت باشگاه مشتریان که با **Django** نوشتم.
مشتری‌ها و خریدهاشون رو ثبت می‌کنه و به‌صورت خودکار امتیاز و سطح وفاداری هر مشتری رو حساب می‌کنه.

## امکانات

- افزودن، ویرایش، حذف و جستجوی مشتری
- ثبت خرید برای هر مشتری و نمایش تاریخچه‌ی خریدها
- محاسبه‌ی خودکار امتیاز (به ازای هر ۱۰,۰۰۰ تومان خرید، ۱ امتیاز)
- تعیین خودکار سطح مشتری: برنزی، نقره‌ای، طلایی
- ورود و نمایش تاریخ به‌صورت شمسی
- گزارش ۱۰ مشتری برتر
- گزارش مشتری‌های غیرفعال (بیش از ۶۰ روز بدون خرید)
- خروجی CSV از لیست مشتری‌ها
- پنل ادمین جنگو
- تست‌های خودکار برای امتیاز، سطح و صفحه‌ها

## ابزارهای استفاده‌شده

Python 3 · Django · SQLite · jdatetime

## قوانین امتیاز و سطح

| سطح | امتیاز |
|------|--------|
| برنزی | کمتر از ۵۰ |
| نقره‌ای | ۵۰ تا ۱۵۰ |
| طلایی | بیشتر از ۱۵۰ |

## نصب و اجرا

```bash
git clone https://github.com/YOUR_USERNAME/customer-club-django.git
cd customer-club-django
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

بعد برو به آدرس http://127.0.0.1:8000/

## اجرای تست‌ها

```bash
python manage.py test
```

## ساختار پروژه

```
customer-club-django/
├── config/          تنظیمات پروژه
├── customers/
│   ├── models.py    مدل‌ها و منطق امتیاز و سطح
│   ├── views.py     ویوها و گزارش‌ها
│   ├── forms.py     فرم‌ها و فیلد تاریخ شمسی
│   ├── urls.py      آدرس‌ها
│   ├── templates/   قالب‌های HTML
│   ├── templatetags/ فیلتر نمایش تاریخ شمسی
│   └── tests.py     تست‌ها
├── manage.py
└── requirements.txt
```