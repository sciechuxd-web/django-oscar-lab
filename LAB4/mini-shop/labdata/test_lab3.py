from django.core.management import call_command
from django.template.loader import get_template
from django.test import TestCase
from oscar.core.loading import get_model

Product = get_model("catalogue", "Product")
ProductAttribute = get_model("catalogue", "ProductAttribute")


class Lab3Test(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_lab", verbosity=0)
        call_command("seed_lab3", verbosity=0)

    def test_template_override(self):
        template = get_template("oscar/catalogue/detail.html")
        self.assertIn("mini-shop/templates", template.origin.name.replace("\\", "/"))

    def test_two_products(self):
        for upc, model, warranty in [
            ("LAB1-TB-BASE", "ThinkBook 16/512", "24"),
            ("LAB1-TB-16-1000", "ThinkBook 16/1000", "36"),
        ]:
            product = Product.objects.get(upc=upc)
            response = self.client.get(product.get_absolute_url())
            self.assertContains(response, 'id="lab3-attributes"')
            self.assertContains(response, model)
            self.assertContains(response, warranty)
            self.assertContains(response, "Lenovo")

    def test_changed_value(self):
        product = Product.objects.get(upc="LAB1-TB-BASE")
        product.attr.warranty_months = "48 miesięcy"
        product.save()
        self.assertContains(self.client.get(product.get_absolute_url()), "48 miesięcy")

    def test_no_attributes(self):
        product = Product.objects.get(upc="LAB1-TB-BASE")
        product.attribute_values.all().delete()
        response = self.client.get(product.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'id="lab3-attributes"')

    def test_additional_attribute(self):
        product = Product.objects.get(upc="LAB1-TB-BASE")
        ProductAttribute.objects.create(
            product_class=product.get_product_class(), name="Kolor", code="colour", type="text"
        )
        product = Product.objects.get(pk=product.pk)
        product.attr.colour = "Grafitowy"
        product.save()
        response = self.client.get(product.get_absolute_url())
        self.assertContains(response, "Kolor")
        self.assertContains(response, "Grafitowy")
