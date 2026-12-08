from decimal import Decimal

import pytest
from django.urls import reverse

from shop.models import Category, Comment, Product

pytestmark = pytest.mark.django_db


class TestProductModel:
    def test_slug_is_generated_on_save(self, make_product):
        product = make_product()

        assert product.slug.startswith("product-")
        assert len(product.slug) <= 191

    def test_provided_slug_is_preserved(self, make_product):
        product = make_product(slug="custom-slug")

        assert product.slug == "custom-slug"

    def test_offed_price_applies_discount(self, make_product):
        product = make_product(
            price=Decimal("1000"), discount=Decimal("10")
        )

        assert product.offed_price == Decimal("900")

    def test_offed_price_without_discount(self, make_product):
        product = make_product(price=Decimal("1000"))

        assert product.offed_price == Decimal("1000")

    @pytest.mark.parametrize(
        "stock, expected", [(0, False), (1, True), (10, True)]
    )
    def test_is_exist(self, make_product, stock, expected):
        assert make_product(stock=stock).is_exist is expected

    @pytest.mark.parametrize(
        "discount, expected",
        [("0", False), ("0.00", False), ("5", True)],
    )
    def test_is_offed(self, make_product, discount, expected):
        product = make_product(discount=Decimal(discount))

        assert product.is_offed is expected

    def test_get_absolute_api_url(self, make_product):
        product = make_product()

        assert product.get_absolute_api_url() == reverse(
            "shop:api-v1:product-detail", kwargs={"slug": product.slug}
        )

    def test_str_returns_title(self, make_product):
        product = make_product(title="A product")

        assert str(product) == "A product"


class TestOtherModels:
    def test_category_str(self, make_category):
        assert str(make_category(name="books")) == "books"

    def test_comment_str(self, make_user, make_product, make_comment):
        user = make_user(phone="09123456789")
        product = make_product(title="A product")
        comment = make_comment(user=user, product=product)

        assert str(comment) == "09123456789 - > A product"
