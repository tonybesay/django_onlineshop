from django.test import TestCase
from catalog.models import Category, Product
from django.urls import reverse


class CatalogModelTests(TestCase):
    def test_product_slug_autogenerates_and_is_unique(self):
        c = Category.objects.create(name="Camisetas")
        p1 = Product.objects.create(category=c, name="Camiseta Blanca", price=10, stock=5)
        p2 = Product.objects.create(category=c, name="Camiseta Blanca", price=12, stock=3)
        self.assertNotEqual(p1.slug, "")
        self.assertNotEqual(p2.slug, "")
        self.assertNotEqual(p1.slug, p2.slug)
        
class CatalogFilterTests(TestCase):
    def setUp(self):
        self.cat_a = Category.objects.create(name="Ropa")
        self.cat_b = Category.objects.create(name="Accesorios")
        # Slugs se autogeneran
        self.p1 = Product.objects.create(category=self.cat_a, name="Camiseta Blanca", description="Algodón", price=10, stock=5, is_active=True)
        self.p2 = Product.objects.create(category=self.cat_a, name="Camiseta Negra", description="Orgánica", price=12, stock=3, is_active=True)
        self.p3 = Product.objects.create(category=self.cat_b, name="Gorra Azul", description="Deportiva", price=8, stock=10, is_active=True)
        self.url = reverse("catalog:product_list")

    def test_filter_by_category_slug(self):
        resp = self.client.get(self.url, {"category": self.cat_b.slug})
        self.assertContains(resp, "Gorra Azul")
        self.assertNotContains(resp, "Camiseta Blanca")
        self.assertNotContains(resp, "Camiseta Negra")

    def test_search_by_query_matches_name_and_description(self):
        # Buscar por "camiseta" debe traer p1 y p2
        resp = self.client.get(self.url, {"q": "camiseta"})
        self.assertContains(resp, "Camiseta Blanca")
        self.assertContains(resp, "Camiseta Negra")
        self.assertNotContains(resp, "Gorra Azul")

        # Buscar por descripción "Algodón" debe traer p1
        resp2 = self.client.get(self.url, {"q": "algodón"})
        self.assertContains(resp2, "Camiseta Blanca")
        self.assertNotContains(resp2, "Camiseta Negra")
        self.assertNotContains(resp2, "Gorra Azul")

    def test_filters_can_be_combined(self):
        # categoría = Ropa y q=negra => solo p2
        resp = self.client.get(self.url, {"category": self.cat_a.slug, "q": "negra"})
        self.assertContains(resp, "Camiseta Negra")
        self.assertNotContains(resp, "Camiseta Blanca")
        self.assertNotContains(resp, "Gorra Azul")