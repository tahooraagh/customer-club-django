import csv
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from .models import Customer
from .forms import CustomerForm, PurchaseForm 
from django.contrib.auth.decorators import login_required
from datetime import date, timedelta
from django.db.models import Q, Sum, Max

@login_required
def customer_list(request):
    query = request.GET.get("q","")
    customer = Customer.objects.all()

    if query:
        customer= customer.filter(
            Q(name__icomtains=query) | Q(phone__icontains=query)
        )
    return render(request, "customers/customer_list.html", {
        "customer":customer,
        "query": query,
    })

@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    purchases = customer.purchases.order_by("-purchase_date")
    return render(request, "customers/customer_detail.html",{
        "customer":customer,
        "purchases":purchases,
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

@login_required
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

@login_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        customer.delete()
        return redirect("customer_list")
    return render (request, "customers/customer_confirm_delete.html",{
        "customer": customer
    })

@login_required
def export_customers_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="customers.csv"'
    response.write("/ufeff")

    writer = csv.writer(response)
    writer.writerow(["نام", "تلفن", "مجموع خرید", "امتیاز", "سطح"])
    for c in Customer.objects.all():
        writer.writerow([c.name, c.phone, c.total_spent(), c.points(), c.level()])
    return response

@login_required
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