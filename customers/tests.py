from datetime import date

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from .models import Customer, Purchase, Redemption


class CustomerLogicTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(name="تست", phone="09120000000")

    def add_purchase(self, amount, purchase_date=None):
        Purchase.objects.create(
            customer=self.customer,
            amount=amount,
            purchase_date=purchase_date or date.today(),
        )

    def test_no_purchase_means_zero(self):
        self.assertEqual(self.customer.total_spent(), 0)
        self.assertEqual(self.customer.points(), 0)
        self.assertEqual(self.customer.level(), "برنزی")

    def test_points_calculation(self):
        self.add_purchase(100000)
        self.assertEqual(self.customer.points(), 10)

    def test_points_round_down(self):
        self.add_purchase(19999)
        self.assertEqual(self.customer.points(), 1)

    def test_multiple_purchases_are_summed(self):
        self.add_purchase(300000)
        self.add_purchase(200000)
        self.assertEqual(self.customer.total_spent(), 500000)

    def test_level_bronze_just_below_50(self):
        self.add_purchase(499999)
        self.assertEqual(self.customer.level(), "برنزی")

    def test_level_silver_at_exactly_50(self):
        self.add_purchase(500000)
        self.assertEqual(self.customer.level(), "نقره‌ای")

    def test_level_silver_at_exactly_150(self):
        self.add_purchase(1500000)
        self.assertEqual(self.customer.level(), "نقره‌ای")

    def test_level_gold_above_150(self):
        self.add_purchase(1510000)
        self.assertEqual(self.customer.level(), "طلایی")

    def test_redeem_reduces_points_but_not_level(self):
        self.add_purchase(1000000)
        Redemption.objects.create(
            customer=self.customer, points_used=100, discount_amount=50000
        )
        self.assertEqual(self.customer.points(), 0)
        self.assertEqual(self.customer.earned_points(), 100)
        self.assertEqual(self.customer.level(), "نقره‌ای")


class ViewTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username="admin", password="pass12345")
        group,_ = Group.objects.get_or_create(name="manager")
        user.groups.add(group)
        self.client.login(username="admin", password="pass12345")

    def test_list_page_loads(self):
        response = self.client.get(reverse("customer_list"))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_loads(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_birthdays_page_loads(self):
        response = self.client.get(reverse("birthdays"))
        self.assertEqual(response.status_code, 200)

    def test_birthdays_invalid_month_does_not_crash(self):
        response = self.client.get(reverse("birthdays") + "?month=abc")
        self.assertEqual(response.status_code, 200)

    def test_duplicate_phone_rejected(self):
        phone = "09120000000"
        Customer.objects.create(name="الف", phone=phone)
        response = self.client.post(reverse("customer_create"), {
            "name": "ب",
            "phone": phone,
        })
        self.assertEqual(Customer.objects.count(), 1)
        self.assertEqual(response.status_code, 200)

    def test_csv_export(self):
        Customer.objects.create(name="الف", phone="09120000000")
        response = self.client.get(reverse("export_csv"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])

    def test_redeem_not_enough_points(self):
        c = Customer.objects.create(name="الف", phone="09123333333")
        self.client.post(reverse("redeem_points", args=[c.pk]), {"count": 1})
        self.assertEqual(c.redemptions.count(), 0)

    def test_purchase_edit(self):
        c = Customer.objects.create(name="الف", phone="09124444444")
        p = Purchase.objects.create(
            customer=c, amount=100000, purchase_date=date.today()
        )
        self.client.post(reverse("purchase_update", args=[p.pk]), {
            "amount": 250000,
            "purchase_date": "1405/01/01",
            "description": "",
        })
        p.refresh_from_db()
        self.assertEqual(p.amount, 250000)

    def test_purchase_delete(self):
        c = Customer.objects.create(name="الف", phone="09124444444")
        p = Purchase.objects.create(
            customer=c, amount=100000, purchase_date=date.today()
        )
        self.client.post(reverse("purchase_delete", args=[p.pk]))
        self.assertEqual(c.purchases.count(), 0)

    def test_purchase_delete_blocked_if_points_spent(self):
        c = Customer.objects.create(name="الف", phone="09125555555")
        p = Purchase.objects.create(
            customer=c, amount=1000000, purchase_date=date.today()
        )
        Redemption.objects.create(
            customer=c, points_used=100, discount_amount=50000
        )
        self.client.post(reverse("purchase_delete", args=[p.pk]))
        self.assertEqual(c.purchases.count(), 1)

    def test_list_level_filter(self):
        gold = Customer.objects.create(name="طلایی", phone="09120000012")
        Purchase.objects.create(customer=gold, amount=2000000, purchase_date=date.today())
        Customer.objects.create(name="برنزی", phone="09123456789")
        response = self.client.get(reverse("customer_list") + "?level=طلایی")
        self.assertEqual(response.status_code, 200)
        names = [c.name for c in response.context["page_obj"]]
        self.assertEqual(names, ["طلایی"])

    def test_list_pagination(self):
        for i in range(12):
            Customer.objects.create(name=f"مشتری{i}", phone=f"0913000{i:04d}")
        response = self.client.get(reverse("customer_list"))
        self.assertEqual(len(response.context["page_obj"]), 10)
        response = self.client.get(reverse("customer_list") + "?page=2")
        self.assertEqual(len(response.context["page_obj"]), 2)

    def test_list_invalid_sort_does_not_crash(self):
        response = self.client.get(reverse("customer_list") + "?sort=xyz&page=abc")
        self.assertEqual(response.status_code, 200)

    def test_note_create_and_delete(self):
        c = Customer.objects.create(name="الف", phone="09123456789")
        self.client.post(reverse("note_create", args=[c.pk]), {"text": "X علاقه مند به"})
        self.assertEqual(c.notes.count(), 1)
        note = c.notes.first()
        self.client.post(reverse("note_delete", args=[note.pk]))
        self.assertEqual(c.notes.count(), 0)

    def test_note_empty_rejected(self):
        c = Customer.objects.create(name="الف", phone="09123456787")
        self.client.post(reverse("note_create", args=[c.pk]), {"text": "    "})
        self.assertEqual(c.notes.count(), 0)

    def test_quick_lookup(self):
        Customer.objects.create(name="الف", phone="09128000001")
        r = self.client.get(reverse("api_lookup") + "?phone=09128000001")
        self.assertTrue(r.json()["found"])
        r = self.client.get(reverse("api_lookup") + "?phone=09120000999")
        self.assertFalse(r.json()["found"])

    def test_quick_purchase_existing_customer(self):
        c = Customer.objects.create(name="الف", phone="09128000002")
        r = self.client.post(reverse("api_quick_purchase"), {
            "phone": "09128000002", "amount": "200000",
        })
        self.assertTrue(r.json()["ok"])
        self.assertEqual(c.purchases.count(), 1)

    def test_quick_purchase_creates_new_customer(self):
        r = self.client.post(reverse("api_quick_purchase"), {
            "phone": "09128000003", "name": "جدید", "amount": "100000",
        })
        self.assertTrue(r.json()["created"])
        self.assertEqual(Customer.objects.filter(phone="09128000003").count(), 1)

    def test_quick_purchase_new_customer_needs_name(self):
        r = self.client.post(reverse("api_quick_purchase"), {
            "phone": "09128000004", "amount": "100000",
        })
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Customer.objects.count(), 0)

    def test_quick_purchase_rejects_bad_amount(self):
        Customer.objects.create(name="الف", phone="09128000005")
        r = self.client.post(reverse("api_quick_purchase"), {
            "phone": "09128000005", "amount": "-5",
        })
        self.assertEqual(r.status_code, 400)

    def test_no_purchase_report(self):
        Customer.objects.create(name="بدون خرید", phone="09129000001")
        buyer = Customer.objects.create(name="خریدار", phone="09129000002")
        Purchase.objects.create(customer=buyer, amount=100000, purchase_date=date.today())
        r = self.client.get(reverse("no_purchase_customers"))
        self.assertEqual(r.status_code, 200)
        names = [c.name for c in r.context["customers"]]
        self.assertEqual(names, ["بدون خرید"])


class RoleTests(TestCase):
    def setUp(self):
        self.seller = User.objects.create_user(username="seller", password="pass12345")
        self.seller.groups.add(Group.objects.create(name="seller"))
        self.manager = User.objects.create_user(username="mgr", password="pass12345")
        self.manager.groups.add(Group.objects.create(name="manager"))
        self.customer = Customer.objects.create(name="الف", phone="09129100001")

    def test_seller_cannot_delete_customer(self):
        self.client.login(username="seller", password="pass12345")
        r = self.client.post(reverse("customer_delete", args=[self.customer.pk]))
        self.assertEqual(r.status_code, 403)
        self.assertEqual(Customer.objects.count(), 1)

    def test_seller_cannot_open_dashboard(self):
        self.client.login(username="seller", password="pass12345")
        r = self.client.get(reverse("dashboard"))
        self.assertEqual(r.status_code, 403)

    def test_seller_can_open_customer_list(self):
        self.client.login(username="seller", password="pass12345")
        r = self.client.get(reverse("customer_list"))
        self.assertEqual(r.status_code, 200)

    def test_manager_can_delete_customer(self):
        self.client.login(username="mgr", password="pass12345")
        self.client.post(reverse("customer_delete", args=[self.customer.pk]))
        self.assertEqual(Customer.objects.count(), 0)
