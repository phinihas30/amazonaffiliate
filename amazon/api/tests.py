from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import AffiliateProduct


class ProductionAccessTests(TestCase):
    def test_backend_home_leads_to_admin_login(self):
        response = self.client.get("/", follow=True)
        self.assertEqual(response.redirect_chain[0], (reverse("admin:index"), 302))
        self.assertContains(response, 'name="username"')

    def test_admin_can_add_a_product_to_the_public_catalog(self):
        admin = get_user_model().objects.create_superuser(username="catalog-admin")
        self.client.force_login(admin)
        response = self.client.post(reverse("admin:api_affiliateproduct_add"), {
            "name": "Test product",
            "product_image_link": "https://example.com/product.jpg",
            "affiliate_full_link": "https://example.com/product",
            "price": "1499.00",
            "review_title": "Test review",
            "rating": 5,
        })
        self.assertRedirects(response, reverse("admin:api_affiliateproduct_changelist"))

        product = AffiliateProduct.objects.get(name="Test product")
        catalog = APIClient().get(reverse("affiliateproduct-list"))
        self.assertEqual(catalog.data[0]["id"], product.id)
        self.assertEqual(catalog.data[0]["price"], "1499.00")

    def test_products_are_public_but_product_writes_require_staff(self):
        client = APIClient()
        self.assertEqual(client.get("/api/products/").status_code, 200)
        self.assertEqual(client.post("/api/products/", {}).status_code, 403)

        user_model = get_user_model()
        reader = user_model.objects.create_user(username="reader")
        client.force_authenticate(user=reader)
        self.assertEqual(client.post("/api/products/", {}).status_code, 403)

        staff = user_model.objects.create_user(username="staff", is_staff=True)
        client.force_authenticate(user=staff)
        self.assertEqual(client.post("/api/products/", {}).status_code, 400)

    def test_admin_bootstrap_without_credentials_does_not_create_a_user(self):
        env = {
            "DJANGO_SUPERUSER_USERNAME": "",
            "DJANGO_SUPERUSER_EMAIL": "",
            "DJANGO_SUPERUSER_PASSWORD": "",
        }
        with patch.dict("os.environ", env):
            call_command("create_superuser_from_env")
        self.assertFalse(get_user_model().objects.filter(is_superuser=True).exists())
