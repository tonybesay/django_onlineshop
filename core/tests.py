from django.test import TestCase
from django.urls import reverse

class CorePagesTests(TestCase):
    def test_home_renders(self):
        resp = self.client.get(reverse("core:home"))
        self.assertEqual(resp.status_code, 200)

    def test_contact_renders(self):
        resp = self.client.get(reverse("core:contact"))
        self.assertEqual(resp.status_code, 200)

    def test_legal_renders(self):
        resp = self.client.get(reverse("core:legal"))
        self.assertEqual(resp.status_code, 200)