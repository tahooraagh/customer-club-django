from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum

class Tag(models.Model):
    name = models.CharField("نام برچسب", max_length=50, unique=True)

    class Meta:
        verbose_name = "برچسب"
        verbose_name_plural = "برچسب‌ها"
        ordering = ["name"]

    def __str__(self):
        return self.name

class Customer(models.Model):
    name = models.CharField("نام", max_length=100)
    phone = models.CharField("شماره تماس", max_length=15, unique=True)
    birth_date = models.DateField("تاریخ تولد", null=True, blank=True)
    tags = models.ManyToManyField(
        Tag, blank=True, related_name="customers", verbose_name="برچسب‌ها"
    )
    created_at = models.DateField("تاریخ ثبت‌نام", auto_now_add=True)

    def __str__(self):
        return self.name

    def total_spent(self):
        result = self.purchases.aggregate(total=Sum("amount"))["total"]
        return result or 0

    def earned_points(self):
        return self.total_spent() // 10000

    def spent_points(self):
        result = self.redemptions.aggregate(t=Sum("points_used"))["t"]
        return result or 0

    def points(self):
        return self.earned_points() - self.spent_points()

    def level(self):
        p = self.earned_points()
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
    amount = models.PositiveIntegerField("مبلغ (تومان)", validators=[MinValueValidator(1)])
    purchase_date = models.DateField("تاریخ خرید")
    description = models.CharField("توضیحات", max_length=200, blank=True)

    def __str__(self):
        return f"{self.customer.name} - {self.amount}"

POINTS_PER_REDEEM = 100 
DISCOUNT_PER_REDEEM = 50000

class Redemption(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="redemptions",
        verbose_name="مشتری",
    )

    points_used = models.PositiveIntegerField("امتیاز مصرف شده")
    discount_amount = models.PositiveIntegerField("مبلغ تخفیف(تومان)")
    created_at = models.DateField("تاریخ", auto_now_add=True)

    def __str__(self):
        return f"{self.customer.name} - {self.points_used}"

class Note(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="notes",
        verbose_name="مشتری",
    )
    text = models.TextField("متن یادداشت")
    created_at = models.DateTimeField("تاریخ", auto_now_add=True)

    def __str__(self):
        return f"{self.customer.name}: {self.text[:20]}"