import csv
from datetime import date, timedelta
from functools import wraps

import jdatetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Max, Q, Sum
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CustomerForm, PurchaseForm
from .models import (
    Customer,
    Note,
    Purchase,
    Redemption,
    Tag,
    POINTS_PER_REDEEM,
    DISCOUNT_PER_REDEEM,
)

def manager_required(view):
    """فقط سوپریوزر یا کاربر گروه manager."""
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        user = request.user
        if user.is_superuser or user.groups.filter(name="manager").exists():
            return view(request, *args, **kwargs)
        raise PermissionDenied
    return wrapper
@login_required
def customer_list(request):
    query = request.GET.get("q", "")
    level = request.GET.get("level", "")
    sort = request.GET.get("sort", "name")
    tag = request.GET.get("tag", "")

    customers = Customer.objects.all()
    if query:
        customers = customers.filter(
            Q(name__icontains=query) | Q(phone__icontains=query)
        )

    if tag:
        customers = customers.filter(tags__id=tag)

    customers = list(customers.prefetch_related("tags"))

    if level in ("برنزی", "نقره‌ای", "طلایی"):
        customers = [c for c in customers if c.level() == level]

    sort_keys = {
        "name": lambda c: c.name,
        "points": lambda c: -c.points(),
        "spent": lambda c: -c.total_spent(),
    }
    if sort not in sort_keys:
        sort = "name"
    customers.sort(key=sort_keys[sort])

    paginator = Paginator(customers, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "customers/customer_list.html", {
        "page_obj": page_obj,
        "query": query,
        "level": level,
        "sort": sort,
        "tag": tag,
        "tags": Tag.objects.order_by("name"),
        "params": params.urlencode(),
    })


@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    purchases = customer.purchases.order_by("-purchase_date")
    return render(request, "customers/customer_detail.html",{
        "customer":customer,
        "purchases":purchases,
        "redemptions": customer.redemptions.order_by("-created_at"),
        "points_per_redeem": POINTS_PER_REDEEM,
        "discount_per_redeem": DISCOUNT_PER_REDEEM,
        "notes": customer.notes.order_by("-created_at"),
    })

@login_required
def customer_create(request):
    form = CustomerForm(request.POST or None)
    if form.is_valid():
        customer = form.save()
        return redirect("customer_detail", pk=customer.pk)
    return render(request, "customers/customer_form.html", {"form":form})

@login_required
def purchase_create(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = PurchaseForm(request.POST or None)
    if form.is_valid():
        purchase = form.save(commit=False)
        purchase.customer = customer
        purchase.save()
        return redirect("customer_detail", pk=customer.pk)
    return render(request, "customers/purchase_form.html", {
        "form": form,
        "customer": customer,
    })

@manager_required
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer)
    if form.is_valid():
        form.save()
        return redirect("customer_detail", pk=customer.pk)
    return render(request, "customers/customer_form.html", {
        "form": form, 
        "title":"ویرایش مشتری",
    })

@manager_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        customer.delete()
        return redirect("customer_list")
    return render (request, "customers/customer_confirm_delete.html",{
        "customer": customer
    })

@manager_required
def export_customers_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="customers.csv"'
    response.write("\ufeff")

    writer = csv.writer(response)
    writer.writerow(["نام", "تلفن", "مجموع خرید", "امتیاز", "سطح"])
    for c in Customer.objects.all():
        writer.writerow([c.name, c.phone, c.total_spent(), c.points(), c.level()])
    return response

@manager_required
def top_customers(request):
    customers = (
        Customer.objects
        .annotate(total=Sum("purchases__amount"))
        .filter(total__isnull=False)
        .order_by("-total")[:10]
    )
    return render(request, "customers/top_customers.html", {"customers": customers})


@login_required
def inactive_customers(request):
    days = 60
    limit_date = date.today() - timedelta(days=days)
    customers = (
        Customer.objects
        .annotate(last_purchase=Max("purchases__purchase_date"))
        .filter(last_purchase__lt=limit_date)
        .order_by("last_purchase")
    )
    return render(request, "customers/inactive_customers.html", {
        "customers": customers,
        "days": days,
    })

JALALI_MONTHS = [
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
]


@manager_required
def dashboard(request):
    today = date.today()
    j_today = jdatetime.date.fromgregorian(date=today)

    total_customers = Customer.objects.count()
    total_sales = Purchase.objects.aggregate(t=Sum("amount"))["t"] or 0

    # فروش ۶ ماه اخیر (شمسی)
    labels, values = [], []
    year, month = j_today.year, j_today.month
    months = []
    for _ in range(6):
        months.append((year, month))
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    months.reverse()

    for y, m in months:
        start = jdatetime.date(y, m, 1).togregorian()
        if m == 12:
            end = jdatetime.date(y + 1, 1, 1).togregorian()
        else:
            end = jdatetime.date(y, m + 1, 1).togregorian()
        total = Purchase.objects.filter(
            purchase_date__gte=start, purchase_date__lt=end
        ).aggregate(t=Sum("amount"))["t"] or 0
        labels.append(JALALI_MONTHS[m - 1])
        values.append(total)

    # تعداد مشتری در هر سطح
    levels = {"برنزی": 0, "نقره‌ای": 0, "طلایی": 0}
    for c in Customer.objects.all():
        levels[c.level()] += 1

    return render(request, "customers/dashboard.html", {
        "total_customers": total_customers,
        "total_sales": total_sales,
        "this_month_sales": values[-1] if values else 0,
        "labels": labels,
        "values": values,
        "level_labels": list(levels.keys()),
        "level_values": list(levels.values()),
    })

@manager_required
@require_POST
def redeem_points(request, pk):
    try:
        count = int(request.POST.get("count", 0))
    except (TypeError, ValueError):
        count = 0

    if count <= 0:
        messages.error(request, "تعداد نامعتبره.")
        return redirect("customer_detail", pk=pk)

    with transaction.atomic():
        customer = get_object_or_404(Customer.objects.select_for_update(), pk=pk)
        needed = count * POINTS_PER_REDEEM
        if needed > customer.points():
            messages.error(request, "امتیاز کافی نیست.")
        else:
            Redemption.objects.create(
                customer=customer,
                points_used=needed,
                discount_amount=count * DISCOUNT_PER_REDEEM,
            )
            messages.success(
                request,
                f"{count * DISCOUNT_PER_REDEEM:,} تومان تخفیف ثبت شد."
            )
    return redirect("customer_detail", pk=pk)

@login_required
def birthdays(request):
    j_today = jdatetime.date.fromgregorian(date=date.today())

    try:
        month = int(request.GET.get("month", j_today.month))
    except ValueError:
        month = j_today.month
    if not 1 <= month <= 12:
        month = j_today.month

    result = []
    for c in Customer.objects.exclude(birth_date__isnull=True):
        j_birth = jdatetime.date.fromgregorian(date=c.birth_date)
        if j_birth.month == month:
            result.append((j_birth.day, c))
    result.sort(key=lambda x: x[0])

    return render(request, "customers/birthdays.html", {
        "items": result,
        "month": month,
        "month_name": JALALI_MONTHS[month - 1],
        "months": list(enumerate(JALALI_MONTHS, start=1)),
        "today_day": j_today.day,
        "is_current_month": month == j_today.month,
    })

@manager_required
def purchase_update(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk)
    form = PurchaseForm(request.POST or None, instance=purchase)
    if form.is_valid():
        form.save()
        messages.success(request, "خرید ویرایش شد.")
        return redirect("customer_detail", pk=purchase.customer.pk)
    return render(request, "customers/purchase_form.html", {
        "form": form,
        "customer": purchase.customer,
        "title": "ویرایش خرید",
    })


@manager_required
def purchase_delete(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk)
    customer = purchase.customer
    if request.method == "POST":
        with transaction.atomic():
            locked_customer = Customer.objects.select_for_update().get(pk=customer.pk)
            locked_purchase = Purchase.objects.select_for_update().get(pk=purchase.pk)
            new_earned = (locked_customer.total_spent() - locked_purchase.amount) // 10000
            if new_earned - locked_customer.spent_points() < 0:
                messages.error(
                    request,
                    "این خرید حذف نمی‌شه چون امتیازش قبلاً خرج تخفیف شده.",
                )
                return redirect("customer_detail", pk=customer.pk)
            locked_purchase.delete()
        messages.success(request, "خرید حذف شد.")
        return redirect("customer_detail", pk=customer.pk)
    return render(request, "customers/purchase_confirm_delete.html", {
        "purchase": purchase,
        "customer": customer,
    })

@login_required
def note_create(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        if text:
            Note.objects.create(customer=customer, text=text)
            messages.success(request, "یادداشت ثبت شد.")
        else:
            messages.error(request, "متن یادداشت خالیه.")
    return redirect("customer_detail", pk=customer.pk)

@manager_required
@require_POST
def note_delete(request, pk):
    note = get_object_or_404(Note, pk=pk)
    customer_pk = note.customer.pk
    note.delete()
    messages.success(request, "یادداشت حذف شد.")
    return redirect("customer_detail", pk=customer_pk)

@login_required
def quick_purchase(request):
    return render(request, "customers/quick_purchase.html")


@login_required
def api_lookup_customer(request):
    phone = request.GET.get("phone", "").strip()
    customer = Customer.objects.filter(phone=phone).first()
    if not customer:
        return JsonResponse({"found": False})
    return JsonResponse({
        "found": True,
        "name": customer.name,
        "points": customer.points(),
        "level": customer.level(),
        "total_spent": customer.total_spent(),
    })


@login_required
def api_quick_purchase(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "فقط POST"}, status=405)

    phone = request.POST.get("phone", "").strip()
    name = request.POST.get("name", "").strip()
    description = request.POST.get("description", "").strip()

    try:
        amount = int(request.POST.get("amount", "0"))
    except ValueError:
        amount = 0

    if not phone:
        return JsonResponse({"ok": False, "error": "شماره تماس لازمه."}, status=400)
    if amount <= 0:
        return JsonResponse({"ok": False, "error": "مبلغ باید بیشتر از صفر باشه."}, status=400)

    customer = Customer.objects.filter(phone=phone).first()
    created = False
    if not customer:
        if not name:
            return JsonResponse({"ok": False, "error": "مشتری جدیده، نام رو وارد کن."}, status=400)
        customer = Customer.objects.create(name=name, phone=phone)
        created = True

    Purchase.objects.create(
        customer=customer,
        amount=amount,
        purchase_date=date.today(),
        description=description,
    )
    return JsonResponse({
        "ok": True,
        "created": created,
        "name": customer.name,
        "points": customer.points(),
        "level": customer.level(),
    })

@login_required
def no_purchase_customers(request):
    customers = (
        Customer.objects
        .filter(purchases__isnull=True)
        .order_by("-created_at")
    )
    return render(request, "customers/no_purchase_customers.html", {
        "customers": customers,
    })
