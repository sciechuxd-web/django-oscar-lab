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
        ProductClass = get_model("catalogue", "ProductClass")
        product_class, _ = ProductClass.objects.get_or_create(
            name="Klawiatura", defaults={"requires_shipping": True, "track_stock": True}
        )
        partner = Partner.objects.get(name="TechShop")
        product, _ = Product.objects.get_or_create(
            upc="LAB4-50",
            defaults={"title": "Klawiatura USB",
                      "product_class": product_class},
        )
        product.title = "Klawiatura USB"
        product.product_class = product_class
        product.description = "Przewodowa klawiatura USB do komputera."
        product.save()
        StockRecord.objects.get_or_create(
            product=product, partner=partner, partner_sku="LAB4-50",
            defaults={"price_currency": "PLN", "price": Decimal("50.00"),
                      "num_in_stock": 100},
        )
        self.stdout.write(self.style.SUCCESS("Klawiatura USB gotowa - cena 50 zl."))
