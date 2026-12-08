import re

import pytest
from django.urls import reverse

from shop.models import Comment

pytestmark = pytest.mark.django_db


def _create_url():
    return reverse("shop:api-v1:create-comment")


def _detail_url(product):
    return reverse("shop:api-v1:product-detail", args=[product.slug])


class TestCreateComment:
    def test_requires_authentication(self, api_client, product):
        response = api_client.post(
            _create_url(),
            {"product": product.id, "rating": 5, "content": "hello"},
        )

        assert response.status_code == 401
        assert Comment.objects.count() == 0

    def test_assigns_authenticated_user_and_persists(
        self, api_client, verified_user, product
    ):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _create_url(),
            {"product": product.id, "rating": 4, "content": "hello"},
        )

        assert response.status_code == 201
        comment = Comment.objects.get(id=response.data["id"])
        assert comment.user_id == verified_user.id
        assert comment.product_id == product.id
        assert comment.content == "hello"
        assert comment.rating == 4
        assert response.data["user"]["full_name"] == "کاربر بی نام"
        assert re.match(
            r"^\d{4}/\d{2}/\d{2} \d{2}:\d{2}$", response.data["created_at"]
        )

    def test_payload_user_field_is_ignored(
        self, api_client, verified_user, make_user, product
    ):
        other = make_user()
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _create_url(),
            {
                "product": product.id,
                "rating": 5,
                "content": "hello",
                "user": other.id,
            },
        )

        assert response.status_code == 201
        comment = Comment.objects.get(id=response.data["id"])
        assert comment.user_id == verified_user.id

    def test_nonexistent_product_returns_400(
        self, api_client, verified_user
    ):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _create_url(),
            {"product": 999999, "rating": 5, "content": "hello"},
        )

        assert response.status_code == 400
        assert "product" in response.data
        assert Comment.objects.count() == 0

    def test_missing_content_returns_400(self, api_client, verified_user, product):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _create_url(), {"product": product.id, "rating": 5}
        )

        assert response.status_code == 400
        assert "content" in response.data

    def test_missing_product_returns_400(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _create_url(), {"rating": 5, "content": "hello"}
        )

        assert response.status_code == 400
        assert "product" in response.data


class TestCommentSerialization:
    def test_comment_is_rendered_inside_product_detail(
        self, api_client, make_user, make_product, make_comment
    ):
        author = make_user()
        author.profile.full_name = "Sara"
        author.profile.save()
        product = make_product()
        make_comment(product=product, user=author, content="excellent", rating=5)

        response = api_client.get(_detail_url(product))

        assert response.status_code == 200
        comments = response.data["comments"]
        assert len(comments) == 1
        assert comments[0]["content"] == "excellent"
        assert comments[0]["user"]["full_name"] == "Sara"

    def test_anonymous_author_fallback_name(
        self, api_client, make_user, make_product, make_comment
    ):
        author = make_user()
        product = make_product()
        make_comment(product=product, user=author, content="ok", rating=3)

        response = api_client.get(_detail_url(product))

        assert response.data["comments"][0]["user"]["full_name"] == (
            "کاربر بی نام"
        )
