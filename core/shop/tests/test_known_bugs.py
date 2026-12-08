import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("rating", [0, -1, 6, 999])
@pytest.mark.xfail(
    strict=True,
    reason=(
        "BUG: Comment.rating is an unconstrained IntegerField, so values "
        "outside the intended 1-5 range are accepted with HTTP 201."
    ),
)
def test_rating_outside_range_is_rejected(
    api_client, verified_user, product, rating
):
    api_client.force_authenticate(user=verified_user)

    response = api_client.post(
        reverse("shop:api-v1:create-comment"),
        {"product": product.id, "rating": rating, "content": "hello"},
    )

    assert response.status_code == 400


@pytest.mark.xfail(
    strict=True,
    reason=(
        "BUG: SpecialSuggestionApiView.get_object returns None when there is "
        "no active suggestion, so the endpoint responds 200 with an empty "
        "object instead of 404."
    ),
)
def test_no_active_suggestion_returns_404(api_client):
    response = api_client.get(
        reverse("shop:api-v1:special-suggestion")
    )

    assert response.status_code == 404
