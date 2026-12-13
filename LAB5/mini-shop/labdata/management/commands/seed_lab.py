from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from oscar.core.loading import get_model

Category = get_model("catalogue", "Category")
ProductClass = get_model("catalogue", "ProductClass")
Product = get_model("catalogue", "Product")
ProductAttribute = get_model("catalogue", "ProductAttribute")
Partner = get_model("partner", "Partner")
StockRecord = get_model("partner", "StockRecord")


class Command(BaseCommand):
    help = "Tworzy przykładowy katalog LAB1 bez duplikowania produktów."

    @transaction.atomic
    def handle(self, *args, **options):
        category = Category.objects.filter(slug="laptopy", depth=1).first()
        if category is None:
            category = Category.add_root(name="Laptopy", slug="laptopy")
        product_class, _ = ProductClass.objects.get_or_create(
            name="Laptop", defaults={"requires_shipping": True, "track_stock": True}
        )
        partner, _ = Partner.objects.get_or_create(name="TechShop", defaults={"code": "techshop"})
        for code, name in (("ram", "RAM"), ("ssd", "SSD")):
            ProductAttribute.objects.get_or_create(
                product_class=product_class, code=code, defaults={"name": name, "type": "text"}
            )

        laptop, _ = Product.objects.get_or_create(
            upc="LAB1-TB-BASE",
            defaults={"title": "Laptop Lenovo ThinkBook", "product_class": product_class,
                      "structure": Product.STANDALONE,
                      "description": "Laptop do pracy i nauki, 16 GB RAM, 512 GB SSD."},
        )
        laptop.attr.ram = "16 GB"
        laptop.attr.ssd = "512 GB"
        laptop.save()
        laptop.categories.add(category)
        self.stock(laptop, partner, "TB-BASE", "2999.00", 10)

        parent, _ = Product.objects.get_or_create(
            upc="LAB1-TB-VARIANTS",
            defaults={"title": "Lenovo ThinkBook – konfiguracje", "product_class": product_class,
                      "structure": Product.PARENT,
                      "description": "Wybierz konfigurację pamięci RAM i dysku SSD."},
        )
        parent.categories.add(category)
        for suffix, ram, ssd, price, qty in [
            ("16-512", "16 GB", "512 GB", "2999.00", 10),
            ("16-1000", "16 GB", "1 TB", "3299.00", 8),
            ("32-1000", "32 GB", "1 TB", "3799.00", 5),
        ]:
            child, _ = Product.objects.get_or_create(
                upc=f"LAB1-TB-{suffix}",
                defaults={"title": f"ThinkBook {ram} RAM / {ssd} SSD",
                          "structure": Product.CHILD, "parent": parent},
            )
            child.attr.ram = ram
            child.attr.ssd = ssd
            child.save()
            self.stock(child, partner, f"TB-{suffix}", price, qty)
        self.stdout.write(self.style.SUCCESS("Katalog LAB1 gotowy: Laptopy, Laptop, TechShop, produkt i trzy warianty."))

    @staticmethod
    def stock(product, partner, sku, price, qty):
        StockRecord.objects.get_or_create(
            partner=partner, partner_sku=sku,
            defaults={"product": product, "price_currency": "PLN",
                      "price": Decimal(price), "num_in_stock": qty},
        )
