from django.urls import path
from . import views

urlpatterns = [
    path("", views.customer_list, name="customer_list"),
    path("new/", views.customer_create, name="customer_create"),
    path("export/", views.export_customers_csv, name="export_csv"),
    path("reports/top/", views.top_customers, name="top_customers"),
    path("reports/inactive/", views.inactive_customers, name="inactive_customers"),
    path("birthdays/", views.birthdays, name="birthdays"),
    path("<int:pk>", views.customer_detail, name="customer_detail"),
    path("<int:pk>/purchase/", views.purchase_create, name="purchase_create"),
    path("<int:pk>/edit/", views.customer_update, name="customer_update"),
    path("<int:pk>/delete/", views.customer_delete, name="customer_delete"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("<int:pk>/redeem/", views.redeem_points, name="redeem_points"),
    
]