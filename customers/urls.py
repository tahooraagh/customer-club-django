from django.urls import path
from . import views

urlpatterns = [
    path("", views.customer_list, name="customer_list"),
    path("new/", views.customer_create, name="customer_create"),
    path("export/", views.export_customers_csv, name="export_csv"),
    path("reports/top/", views.top_customers, name="top_customers"),
    path("reports/inactive/", views.inactive_customers, name="inactive_customers"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("birthdays/", views.birthdays, name="birthdays"),
    path("purchase/<int:pk>/edit/", views.purchase_update, name="purchase_update"),
    path("purchase/<int:pk>/delete/", views.purchase_delete, name="purchase_delete"),
    path("quick/", views.quick_purchase, name="quick_purchase"),
    path("api/lookup/", views.api_lookup_customer, name="api_lookup"),
    path("api/quick-purchase/", views.api_quick_purchase, name="api_quick_purchase"),
    path("reports/no-purchase/", views.no_purchase_customers, name="no_purchase_customers"),
    path("<int:pk>/note/", views.note_create, name="note_create"),
    path("<int:pk>", views.customer_detail, name="customer_detail"),
    path("<int:pk>/purchase/", views.purchase_create, name="purchase_create"),
    path("<int:pk>/edit/", views.customer_update, name="customer_update"),
    path("<int:pk>/delete/", views.customer_delete, name="customer_delete"),
    path("<int:pk>/redeem/", views.redeem_points, name="redeem_points"),
    path("note/<int:pk>/delete/", views.note_delete, name="note_delete"),
    
]