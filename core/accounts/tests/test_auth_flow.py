import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.models import OtpCode

pytestmark = pytest.mark.django_db


def _login(api_client, user):
    otp = OtpCode.objects.create(user=user)
    otp.refresh_from_db()
    return api_client.post(
        reverse("accounts:api-v1:login-otp"),
        {"phone": user.phone, "otp_code": otp.otp_code},
    )


def test_access_token_authenticates_protected_endpoint(api_client, make_user):
    user = make_user(phone="09123456789", is_verified=False)

    login_response = _login(api_client, user)
    assert login_response.status_code == 200

    client = APIClient()
    client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}"
    )
    response = client.get(reverse("accounts:api-v1:user-info"))

    assert response.status_code == 200
    assert response.data["id"] == user.id


def test_refresh_token_returns_new_access_token(api_client, make_user):
    user = make_user(phone="09123456789", is_verified=False)
    login_response = _login(api_client, user)

    response = api_client.post(
        reverse("accounts:api-v1:refresh-token"),
        {"refresh": login_response.data["refresh"]},
    )

    assert response.status_code == 200
    assert "access" in response.data
    assert response.data["access"]
