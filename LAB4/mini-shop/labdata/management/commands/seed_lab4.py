from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from oscar.core.loading import get_model


class Command(BaseCommand):
    help = "Dodaje produkt do testow koszyka LAB4."

    @transaction.atomic
    def handle(self, *args, **options):
        Product = get_model("catalogue", "Product")
        Partner = get_model("partner", "Partner")
        StockRecord = get_model("partner", "StockRecord")
        source = Product.objects.get(upc="LAB1-TB-BASE")
        partner = Partner.objects.get(name="TechShop")
        product, _ = Product.objects.get_or_create(
            upc="LAB4-50",
            defaults={"title": "Produkt testowy LAB4 - 50 zl",
                      "product_class": source.product_class},
        )
        StockRecord.objects.get_or_create(
            product=product, partner=partner, partner_sku="LAB4-50",
            defaults={"price_currency": "PLN", "price": Decimal("50.00"),
                      "num_in_stock": 100},
        )
        self.stdout.write(self.style.SUCCESS("Produkt testowy LAB4 gotowy."))
