from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from shop.models import SpecialSuggestion

pytestmark = pytest.mark.django_db


def _url():
    return reverse("shop:api-v1:special-suggestion")


def test_returns_active_suggestion_with_products(api_client, make_product):
    product = make_product()
    suggestion = SpecialSuggestion.objects.create(
        end_at=timezone.now() + timedelta(days=1), is_active=True
    )
    suggestion.products.add(product)

    response = api_client.get(_url())

    assert response.status_code == 200
    assert response.data["is_active"] is True
    assert len(response.data["products"]) == 1
    assert response.data["products"][0]["id"] == product.id
    assert response.data["remaining_sconds"] > 0


def test_inactive_suggestion_is_status_404_returned(api_client, make_product):
    product = make_product()
    suggestion = SpecialSuggestion.objects.create(
        end_at=timezone.now() + timedelta(days=1), is_active=False
    )
    suggestion.products.add(product)

    response = api_client.get(_url())

    assert response.status_code == 404
    products = response.data.get("products") or []
    assert all(item["id"] != product.id for item in products)
