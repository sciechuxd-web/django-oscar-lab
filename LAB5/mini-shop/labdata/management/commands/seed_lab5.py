from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from oscar.core.loading import get_model


class Command(BaseCommand):
    help = "Dodaje klawiature za 125 zl do testow punktow lojalnosciowych."

    @transaction.atomic
    def handle(self, *args, **options):
        ProductClass = get_model("catalogue", "ProductClass")
        Product = get_model("catalogue", "Product")
        Partner = get_model("partner", "Partner")
        StockRecord = get_model("partner", "StockRecord")
        product_class, _ = ProductClass.objects.get_or_create(
            name="Klawiatura", defaults={"requires_shipping": True, "track_stock": True}
        )
        product, _ = Product.objects.get_or_create(
            upc="LAB5-125",
            defaults={"title": "Klawiatura mechaniczna USB", "product_class": product_class,
                      "description": "Klawiatura USB do pracy i nauki."},
        )
        partner, _ = Partner.objects.get_or_create(name="TechShop", defaults={"code": "techshop"})
        StockRecord.objects.get_or_create(
            product=product, partner=partner, partner_sku="LAB5-125",
            defaults={"price_currency": "PLN", "price": Decimal("125.00"), "num_in_stock": 20},
        )
        self.stdout.write(self.style.SUCCESS("Klawiatura LAB5 za 125 zl gotowa."))
