from django.db import models
from django.db.models import Sum


class Customer(models.Model):
    name = models.CharField("نام", max_length=100)
    phone = models.CharField("شماره تماس", max_length=15, unique=True)
    birth_date = models.DateField("تاریخ تولد", null=True, blank=True)
    created_at = models.DateField("تاریخ ثبت‌نام", auto_now_add=True)

    def __str__(self):
        return self.name

    def total_spent(self):
        result = self.purchases.aggregate(total=Sum("amount"))["total"]
        return result or 0

    def points(self):
        return self.total_spent() // 10000

    def level(self):
        p = self.points()
        if p < 50:
            return "برنزی"
        elif p <= 150:
            return "نقره‌ای"
        return "طلایی"


class Purchase(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="purchases",
        verbose_name="مشتری",
    )
    amount = models.PositiveIntegerField("مبلغ (تومان)")
    purchase_date = models.DateField("تاریخ خرید")
    description = models.CharField("توضیحات", max_length=200, blank=True)

    def __str__(self):
        return f"{self.customer.name} - {self.amount}"