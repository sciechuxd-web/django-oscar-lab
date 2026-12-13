from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from oscar.apps.order.signals import order_placed
from oscar.core.loading import get_model

from .models import LoyaltyAccount, LoyaltyTransaction
from .signals import award_points_after_order


class LoyaltyTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="loyalty-test", email="loyalty@example.test", password="test-local-only-123"
        )

    def order(self, total="125.00", number="TEST-125", user_id=None):
        return SimpleNamespace(
            user_id=self.user.pk if user_id is None else user_id,
            number=number, total_incl_tax=Decimal(total),
        )

    def award(self, order):
        award_points_after_order(sender=self.__class__, order=order)

    def test_guest_redirects_to_login(self):
        response = self.client.get(reverse("loyalty-account"))
        self.assertRedirects(
            response, reverse("customer:login") + "?next=/loyalty/",
            fetch_redirect_response=False,
        )

    def test_new_account_has_zero_points_and_no_history(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("loyalty-account"))
        self.assertContains(response, 'id="loyalty-points">0</strong>')
        self.assertContains(response, "Brak historii punktów.")
        self.assertEqual(LoyaltyAccount.objects.get(user=self.user).points, 0)

    @override_settings(LOYALTY_POINT_VALUE=Decimal("10.00"))
    def test_initial_rate_125_gives_12_points(self):
        self.award(self.order())
        self.assertEqual(LoyaltyAccount.objects.get(user=self.user).points, 12)

    def test_final_rate_125_gives_25_points(self):
        self.award(self.order())
        self.assertEqual(LoyaltyAccount.objects.get(user=self.user).points, 25)
        self.assertEqual(LoyaltyTransaction.objects.get().points, 25)

    def test_repeated_order_is_counted_once(self):
        order = self.order()
        self.award(order)
        self.award(order)
        self.assertEqual(LoyaltyAccount.objects.get(user=self.user).points, 25)
        self.assertEqual(LoyaltyTransaction.objects.count(), 1)

    def test_points_accumulate_for_different_orders(self):
        self.award(self.order(number="FIRST"))
        self.award(self.order(total="50", number="SECOND"))
        self.assertEqual(LoyaltyAccount.objects.get(user=self.user).points, 35)
        self.assertEqual(LoyaltyTransaction.objects.count(), 2)

    def test_only_full_five_zloty_award_points(self):
        for value, expected in [("0", 0), ("4.99", 0), ("5", 1), ("9.99", 1), ("10", 2)]:
            with self.subTest(value=value):
                before = LoyaltyAccount.objects.filter(user=self.user).values_list("points", flat=True).first() or 0
                self.award(self.order(total=value, number="BOUNDARY-" + value))
                after = LoyaltyAccount.objects.filter(user=self.user).values_list("points", flat=True).first() or 0
                self.assertEqual(after - before, expected)

    def test_guest_order_awards_nothing(self):
        order = self.order()
        order.user_id = None
        self.award(order)
        self.assertFalse(LoyaltyAccount.objects.exists())
        self.assertFalse(LoyaltyTransaction.objects.exists())

    def test_each_customer_sees_own_history(self):
        other = get_user_model().objects.create_user(username="other", email="other@example.test")
        self.award(self.order(number="OWN-ORDER"))
        self.award(self.order(number="OTHER-ORDER", user_id=other.pk))
        self.client.force_login(self.user)
        response = self.client.get(reverse("loyalty-account"))
        self.assertContains(response, "OWN-ORDER")
        self.assertNotContains(response, "OTHER-ORDER")

    def test_failed_balance_update_rolls_back_transaction(self):
        account = LoyaltyAccount.objects.create(user=self.user, points=7)
        with patch("django.db.models.query.QuerySet.update", side_effect=RuntimeError("test rollback")):
            with self.assertRaises(RuntimeError):
                self.award(self.order())
        account.refresh_from_db()
        self.assertEqual(account.points, 7)
        self.assertFalse(LoyaltyTransaction.objects.exists())


class LoyaltyCheckoutTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("oscar_populate_countries", verbosity=0)
        call_command("seed_lab5", verbosity=0)
        cls.user = get_user_model().objects.create_user(
            username="checkout-test", email="checkout@example.test", password="test-local-only-123"
        )

    def test_real_checkout_awards_25_points_and_signal_replay_is_safe(self):
        Product = get_model("catalogue", "Product")
        Country = get_model("address", "Country")
        Order = get_model("order", "Order")
        product = Product.objects.get(upc="LAB5-125")
        self.client.force_login(self.user)
        self.client.post(reverse("basket:add", kwargs={"pk": product.pk}), {"quantity": 1})
        self.client.post(reverse("checkout:shipping-address"), {
            "first_name": "Jan", "last_name": "Testowy", "line1": "Testowa 1",
            "line4": "Gorzow Wielkopolski", "postcode": "66-400",
            "country": Country.objects.get(iso_3166_1_a2="PL").pk,
            "phone_number": "+48123456789",
        }, follow=True)
        response = self.client.post(reverse("checkout:preview"), {"action": "place_order"}, follow=True)
        self.assertEqual(response.status_code, 200)
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.total_incl_tax, Decimal("125.00"))
        account = LoyaltyAccount.objects.get(user=self.user)
        self.assertEqual(account.points, 25)
        tx = LoyaltyTransaction.objects.get(order_number=order.number)
        self.assertEqual(tx.account, account)
        order_placed.send(sender=self.__class__, order=order, user=self.user)
        account.refresh_from_db()
        self.assertEqual(account.points, 25)
        self.assertEqual(LoyaltyTransaction.objects.count(), 1)
        response = self.client.get(reverse("loyalty-account"))
        self.assertContains(response, order.number)
        self.assertContains(response, "+25 pkt")
