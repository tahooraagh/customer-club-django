import jdatetime 
from django import forms
from .models import Customer, Purchase, Tag


class JalaliDateField(forms.DateField):
    """ورودی شمسی میگیره و میلادی برمیگردونه."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault(
            "widget",
            forms.TextInput(attrs={"placeholder":"1384/5/17 for example"})
        )
        super().__init__(*args, **kwargs)

    def prepare_value(self, value):

        if hasattr(value, "year"):
            return jdatetime.date.fromgregorian(date=value).strftime("%Y/%m/%d")
        return value

    def to_python(self, value):
        if value in self.empty_values:
            return None
        value = str(value).strip().replace("-", "/")
        value = value.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))
        try:
            y, m, d = (int(x) for x in value.split("/"))
            return jdatetime.date(y, m, d).togregorian()
        except (ValueError, TypeError):
            raise forms.ValidationError(
                "تاریخ نامعتبره٬ مثل ۱۳۸۴/۵/۷ وارد کن."
            )

class CustomerForm(forms.ModelForm):
    birth_date = JalaliDateField(label="تاریخ تولد", required=False)

    class Meta:
        model = Customer
        fields = ["name", "phone", "birth_date"]


class PurchaseForm(forms.ModelForm):
    purchase_date = JalaliDateField(label="تاریخ خرید")
    amount = forms.IntegerField(label="مبلغ (تومان)", min_value=1)
    tags = forms.ModelMultipleChoiceField(
        label = "برچسب‌ها",
        queryset = Tag.objects.none(),
        required = False,
        widget = forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Purchase
        fields = ["amount", "purchase_date", "description", "tags"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["tags"].queryset = Tag.objects.order_by("name")

