from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from oscar.core.loading import get_model

Product = get_model("catalogue", "Product")
ProductClass = get_model("catalogue", "ProductClass")
ProductAttribute = get_model("catalogue", "ProductAttribute")


class Command(BaseCommand):
    help = "Dodaje przykładowe atrybuty LAB3 do istniejących produktów."

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            product_class = ProductClass.objects.get(name="Laptop")
            products = [
                (Product.objects.get(upc="LAB1-TB-BASE"), "ThinkBook 16/512", "24", "Aluminium"),
                (Product.objects.get(upc="LAB1-TB-16-1000"), "ThinkBook 16/1000", "36", "Aluminium i tworzywo"),
            ]
        except (ProductClass.DoesNotExist, Product.DoesNotExist) as exc:
            raise CommandError("Najpierw wykonaj python manage.py seed_lab") from exc
        for code, name in [
            ("manufacturer", "Producent"),
            ("model", "Model"),
            ("warranty_months", "Okres gwarancji (miesiące)"),
            ("material", "Materiał"),
        ]:
            attribute, _ = ProductAttribute.objects.get_or_create(
                product_class=product_class, code=code,
                defaults={"name": name, "type": "text", "required": False},
            )
            if attribute.type != "text":
                raise CommandError(f"Atrybut {code} nie jest tekstowy")
        for product, model, warranty, material in products:
            for code, value in [
                ("manufacturer", "Lenovo"), ("model", model),
                ("warranty_months", warranty), ("material", material),
            ]:
                if not product.attribute_values.filter(attribute__code=code).exists():
                    setattr(product.attr, code, value)
            product.save()
        self.stdout.write(self.style.SUCCESS("Dodano dane demonstracyjne LAB3."))
