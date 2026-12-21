from django.test import SimpleTestCase, TestCase, override_settings

from .models import AffiliateProduct, ProductClick


class HealthTests(SimpleTestCase):
    def test_health_does_not_wake_database(self):
        response = self.client.get("/healthz/", secure=True)
        self.assertEqual(response.json(), {"status": "ok"})


class StoreTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = AffiliateProduct.objects.create(
            name="Sample", price="25.00", product_image_link="https://example.org/a.jpg",
            affiliate_full_link="https://example.org/product",
        )

    def test_catalogue_and_detail(self):
        self.assertEqual(self.client.get("/api/products/", secure=True).json()[0]["name"], "Sample")
        detail = self.client.get(f"/api/products/{self.product.pk}/", secure=True)
        self.assertEqual(detail.json()["slug"], "sample")

    def test_catalogue_is_read_only(self):
        detail = f"/api/products/{self.product.pk}/"
        self.assertEqual(self.client.post("/api/products/", secure=True).status_code, 405)
        for method in ("put", "patch", "delete"):
            self.assertEqual(getattr(self.client, method)(detail, secure=True).status_code, 405)
        self.assertEqual(AffiliateProduct.objects.count(), 1)

    @override_settings(CORS_ALLOWED_ORIGINS=["https://shop.example.org"])
    def test_frontend_origin(self):
        origin = "https://shop.example.org"
        response = self.client.get("/api/products/", HTTP_ORIGIN=origin, secure=True)
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], origin)
        other = self.client.get("/api/products/", HTTP_ORIGIN="https://other.example.org", secure=True)
        self.assertNotIn("Access-Control-Allow-Origin", other.headers)

    def test_click_redirect(self):
        response = self.client.get(f"/api/track-product-click/{self.product.pk}/", secure=True)
        self.assertRedirects(response, self.product.affiliate_full_link, fetch_redirect_response=False)
        self.assertEqual(ProductClick.objects.get().product_name, "Sample")
