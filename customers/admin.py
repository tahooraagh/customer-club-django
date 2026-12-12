from django.contrib import admin
from .models import Customer, Purchase


class PurchaseInline(admin.TabularInline):
    model = Purchase
    extra = 1

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "total_spent", "points", "level")
    search_fields = ("name", "phone")
    inlines = [PurchaseInline]

admin.site.register(Purchase)
