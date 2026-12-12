from decimal import Decimal
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from mini_shop.context_processors import delivery_progress


class DeliveryProgressTest(TestCase):
    def test_thresholds(self):
        for threshold, total, remaining, achieved in [
            ("200", "0", "200", False),
            ("200", "150", "50", False),
            ("200", "200", "0", True),
            ("250", "0", "250", False),
            ("250", "150", "100", False),
            ("250", "200", "50", False),
            ("250", "250", "0", True),
            ("250", "300", "0", True),
        ]:
            with self.subTest(threshold=threshold, total=total):
                with patch("mini_shop.context_processors.FREE_SHIPPING_THRESHOLD", Decimal(threshold)):
                    request = SimpleNamespace(basket=SimpleNamespace(total_incl_tax=Decimal(total)))
                    result = delivery_progress(request)
                    self.assertEqual(result["free_shipping_remaining"], Decimal(remaining))
                    self.assertEqual(result["free_shipping_achieved"], achieved)
                    self.assertEqual(result["free_shipping_threshold"], Decimal(threshold))

    def test_missing_basket(self):
        self.assertEqual(delivery_progress(SimpleNamespace())["free_shipping_remaining"], Decimal("250"))
