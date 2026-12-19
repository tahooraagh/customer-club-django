import jdatetime 
from django import template

register = template.Library()

@register.filter
def to_jalali(value):
    if not value:
        return ""
    return jdatetime.date.fromgregorian(date=value).strftime("%Y/%m/%d")

JALALI_MONTHS = [
    "فروردین", "اردیبهشت" , "خرداد" , "تیر" , "مرداد" , "شهریور",
    "مهر" , "آبان", "آذر", "دی", "بهمن", "اسفند"
]

@register.filter
def level_class(value):
    return {
        "برنزی": "level-bronze",
        "نقره‌ای": "level-silver",
        "طلایی": "level-gold",

    }.get(value, "")