from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient


class ProductionAccessTests(TestCase):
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
