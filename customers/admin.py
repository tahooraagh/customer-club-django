from django.contrib import admin
from .models import Customer, Purchase, Tag


class PurchaseInline(admin.TabularInline):
    model = Purchase
    extra = 1

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "total_spent", "points", "level")
    search_fields = ("name", "phone")
    inlines = [PurchaseInline]
    list_filter = ("tags",)
    filter_horizontal = ("tags",)

@admin.register
class TagAdmin(admin.ModelAdmin):
    search_fields = ("name",)

admin.site.register(Purchase)
