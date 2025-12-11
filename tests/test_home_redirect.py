# online_shop/tests/test_home_redirect_django.py
from django.test import TestCase
from django.urls import reverse

class HomeRedirectTest(TestCase):
    def test_home_redirects_to_product_list(self):
        resp = self.client.get(reverse("home"))
        self.assertIn(resp.status_code, (301, 302))
        location = resp.headers.get("Location") or getattr(resp, "url", "")
        self.assertIn("/catalog/", location)