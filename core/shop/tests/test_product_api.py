import pytest
from django.urls import reverse

from shop.models import CharacteristicProduct, ImageProduct

pytestmark = pytest.mark.django_db


def _list_url():
    return reverse("shop:api-v1:product-list")


def _detail_url(product):
    return reverse("shop:api-v1:product-detail", args=[product.slug])


class TestProductList:
    def test_empty_database_returns_empty_result(self, api_client):
        response = api_client.get(_list_url())

        assert response.status_code == 200
        assert response.data["count"] == 0
        assert response.data["result"] == []

    def test_returns_paginated_envelope(self, api_client, make_product):
        make_product()
        make_product()

        response = api_client.get(_list_url())

        assert response.status_code == 200
        assert set(response.data) == {"links", "count", "total_pages", "result"}
        assert set(response.data["links"]) == {"next", "previous"}
        assert response.data["count"] == 2
        assert response.data["total_pages"] == 1
        assert len(response.data["result"]) == 2

    def test_list_items_omit_detail_only_fields(
        self, api_client, make_product
    ):
        make_product()

        item = api_client.get(_list_url()).data["result"][0]

        assert "id" in item
        assert "slug" in item
        assert "relative_url" in item
        assert "absolute_url" in item
        for field in ("description", "comments", "galary", "Specifications"):
            assert field not in item

    def test_page_size_limits_results(self, api_client, make_product):
        for _ in range(3):
            make_product()

        response = api_client.get(_list_url(), {"page_size": 2})

        assert response.status_code == 200
        assert response.data["count"] == 3
        assert response.data["total_pages"] == 2
        assert len(response.data["result"]) == 2
        assert response.data["links"]["next"] is not None

    def test_filter_by_category_name(
        self, api_client, make_category, make_product
    ):
        books = make_category(name="books")
        games = make_category(name="games")
        book = make_product(category=books)
        make_product(category=games)

        response = api_client.get(_list_url(), {"category__name": "books"})

        assert response.status_code == 200
        assert [item["id"] for item in response.data["result"]] == [book.id]

    def test_filter_by_tag(self, api_client, make_product):
        special = make_product(tag="Special")
        make_product(tag="Best-Seller")
        make_product()

        response = api_client.get(_list_url(), {"tag": "Special"})

        assert response.status_code == 200
        assert [item["id"] for item in response.data["result"]] == [special.id]

    def test_search_by_title(self, api_client, make_product):
        match = make_product(title="UniqueWidget")
        make_product(title="SomethingElse")

        response = api_client.get(_list_url(), {"search": "UniqueWidget"})

        assert response.status_code == 200
        assert [item["id"] for item in response.data["result"]] == [match.id]

    def test_ordering_by_price(self, api_client, make_product):
        cheap = make_product(price="100")
        expensive = make_product(price="300")
        middle = make_product(price="200")

        ascending = api_client.get(_list_url(), {"ordering": "price"})
        descending = api_client.get(_list_url(), {"ordering": "-price"})

        assert [i["id"] for i in ascending.data["result"]] == [
            cheap.id,
            middle.id,
            expensive.id,
        ]
        assert [i["id"] for i in descending.data["result"]] == [
            expensive.id,
            middle.id,
            cheap.id,
        ]


class TestProductDetail:
    def test_returns_full_detail_payload(
        self, api_client, make_category, make_product, make_user, make_comment
    ):
        category = make_category(name="electronics")
        product = make_product(category=category, description="<p>rich</p>")
        ImageProduct.objects.create(product=product, img="/media/x.png")
        CharacteristicProduct.objects.create(
            product=product, key="color", value="red"
        )
        author = make_user()
        author.profile.full_name = "Ali"
        author.profile.save()
        make_comment(
            product=product, user=author, content="great", rating=4
        )

        response = api_client.get(_detail_url(product))

        assert response.status_code == 200
        data = response.data
        assert data["id"] == product.id
        assert data["slug"] == product.slug
        assert data["description"] == "<p>rich</p>"
        assert data["category"]["name"] == "electronics"
        assert len(data["galary"]) == 1
        assert len(data["Specifications"]) == 1
        assert len(data["comments"]) == 1
        assert data["comments"][0]["content"] == "great"
        assert data["comments"][0]["user"]["full_name"] == "Ali"
        assert "related_products" in data
        assert "relative_url" not in data
        assert "absolute_url" not in data

    def test_related_products_exclude_itself(
        self, api_client, make_category, make_product
    ):
        category = make_category(name="shared")
        target = make_product(category=category)
        sibling = make_product(category=category)
        unrelated = make_product()

        response = api_client.get(_detail_url(target))

        assert response.status_code == 200
        related_ids = {item["id"] for item in response.data["related_products"]}
        assert sibling.id in related_ids
        assert target.id not in related_ids
        assert unrelated.id not in related_ids

    def test_nonexistent_product_returns_404(self, api_client):
        response = api_client.get(
            reverse("shop:api-v1:product-detail", args=["does-not-exist"])
        )

        assert response.status_code == 404
