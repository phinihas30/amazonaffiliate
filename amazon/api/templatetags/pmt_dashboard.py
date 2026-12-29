"""Read-only product summary for the admin home page."""
import re

from django import template
from django.contrib import admin
from django.db.models import Count, Q
from django.urls import reverse

from ..models import AffiliateProduct


register = template.Library()


@register.simple_tag(takes_context=True)
def product_overview(context):
    request = context["request"]
    products = admin.site.get_model_admin(AffiliateProduct)
    overview = {}
    if products.has_add_permission(request):
        overview["add_url"] = reverse("admin:api_affiliateproduct_add")
    if not products.has_view_or_change_permission(request):
        return overview

    # Use the same permissions, ordering and filters as the product list.
    catalog = products.get_queryset(request)
    counts = catalog.aggregate(
        total=Count("pk"),
        published=Count("pk", filter=Q(review_published=True)),
        featured=Count("pk", filter=Q(is_featured=True)),
    )
    overview["list_url"] = reverse("admin:api_affiliateproduct_changelist")
    overview["stats"] = [
        ("Products", counts["total"], ""),
        ("Published reviews", counts["published"], "?review_published__exact=1"),
        ("Unpublished reviews", counts["total"] - counts["published"], "?review_published__exact=0"),
        ("Featured products", counts["featured"], "?is_featured__exact=1"),
    ]
    rows = []
    for item in catalog.only(
        "name", "review_title", "product_image_link", "review_published",
        "is_featured", "price", "rating", "created_at",
    )[:6]:
        if not products.has_view_or_change_permission(request, item):
            continue
        title = re.split(r"\s+review\b", item.review_title, maxsplit=1, flags=re.I)[0].strip()
        rows.append({
            "item": item,
            "label": title or item.name,
            "url": reverse("admin:api_affiliateproduct_change", args=[item.pk]),
        })
    overview["rows"] = rows
    return overview
