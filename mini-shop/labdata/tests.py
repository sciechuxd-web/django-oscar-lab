from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from oscar.core.loading import get_model

Product = get_model("catalogue", "Product")
Order = get_model("order", "Order")
Country = get_model("address", "Country")


class LabShopTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("oscar_populate_countries", verbosity=0)
        call_command("seed_lab", verbosity=0)

    def test_catalogue_and_variants(self):
        laptop = Product.objects.get(upc="LAB1-TB-BASE")
        parent = Product.objects.get(upc="LAB1-TB-VARIANTS")
        self.assertEqual(parent.children.count(), 3)
        self.assertEqual(laptop.stockrecords.get().price, Decimal("2999.00"))
        self.assertEqual(laptop.stockrecords.get().num_in_stock, 10)
        self.assertEqual(laptop.categories.get().name, "Laptopy")
        self.assertEqual(laptop.get_product_class().name, "Laptop")
        self.assertEqual(laptop.stockrecords.get().partner.name, "TechShop")
        self.assertContains(self.client.get(reverse("catalogue:index")), "Laptop Lenovo ThinkBook")
        self.assertContains(self.client.get(parent.get_absolute_url()), "ThinkBook")
        self.assertContains(self.client.get(laptop.categories.get().get_absolute_url()), "Laptop Lenovo ThinkBook")
        self.assertContains(self.client.get("/search/", {"q": "ThinkBook"}), "Laptop Lenovo ThinkBook")
        call_command("seed_lab", verbosity=0)
        self.assertEqual(Product.objects.count(), 5)

    def test_basket_checkout_and_dashboard(self):
        laptop = Product.objects.get(upc="LAB1-TB-BASE")
        result = self.client.post(reverse("basket:add", kwargs={"pk": laptop.pk}),
                                  {"quantity": 1}, follow=True)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.context["basket"].num_items, 1)
        response = self.client.get(reverse("basket:summary"))
        formset = response.context["formset"]
        data = {f"form-{key}": value for key, value in formset.management_form.initial.items()}
        data.update({"form-0-id": formset.forms[0].instance.pk, "form-0-quantity": 2})
        response = self.client.post(reverse("basket:summary"), data, follow=True)
        self.assertEqual(response.context["basket"].num_items, 2)
        self.assertEqual(response.context["basket"].total_incl_tax, Decimal("5998.00"))
        self.assertEqual(Order.objects.count(), 0)

        customer = get_user_model().objects.create_user(
            username="labcustomer", email="customer@example.test", password="test-only-local-123"
        )
        self.client.force_login(customer)
        self.assertEqual(self.client.get("/checkout/", follow=True).status_code, 200)
        response = self.client.post(reverse("checkout:shipping-address"), {
            "first_name": "Jan", "last_name": "Testowy", "line1": "ul. Testowa 1",
            "line4": "Gorzow Wielkopolski", "postcode": "66-400",
            "country": Country.objects.get(iso_3166_1_a2="PL").pk,
            "phone_number": "+48123456789",
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.request["PATH_INFO"], reverse("checkout:payment-details"))
        response = self.client.get(reverse("checkout:preview"))
        self.assertEqual(response.status_code, 200)
        response = self.client.post(reverse("checkout:preview"),
                                    {"action": "place_order"}, follow=True)
        self.assertEqual(response.status_code, 200)
        order = Order.objects.get()
        self.assertEqual(order.status, "Pending")
        self.assertEqual(order.user, customer)
        self.assertEqual(order.total_incl_tax, Decimal("5998.00"))
        self.assertEqual(order.lines.get().quantity, 2)
        self.assertEqual(order.lines.get().product, laptop)
        self.assertEqual(order.currency, "PLN")
        print(f"LAB1: order={order.number}, status={order.status}, customer={customer.email}, "
              f"quantity={order.lines.get().quantity}, total={order.total_incl_tax} {order.currency}")
        administrator = get_user_model().objects.create_superuser(
            username="labadmin", email="admin@example.test", password="test-only-local-456"
        )
        self.client.force_login(administrator)
        result = self.client.get(reverse("dashboard:order-list"))
        self.assertContains(result, order.number)
