from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from accounts.models import OtpCode

pytestmark = pytest.mark.django_db


def _url():
    return reverse("accounts:staff_login")


def _otp_for(user):
    otp = OtpCode.objects.create(user=user)
    otp.refresh_from_db()
    return otp


@pytest.mark.xfail(
    strict=True,
    reason=(
        "BUG: templates/accounts/login.html references the non-existent "
        "URL name 'accounts:api-v1:send-code-email', so rendering the login "
        "page raises NoReverseMatch."
    ),
)
def test_get_renders_login_page(client):
    response = client.get(_url())

    assert response.status_code == 200


def test_missing_code_returns_400(client, make_user):
    user = make_user(is_staff=True)

    response = client.post(_url(), {"phone": user.phone})

    assert response.status_code == 400
    assert response.json()["error"] == "otp-code is required !"


def test_non_staff_user_is_rejected(client, make_user):
    user = make_user(is_staff=False)
    otp = _otp_for(user)

    response = client.post(
        _url(), {"phone": user.phone, "otp_code": otp.otp_code}
    )

    assert response.status_code == 400


def test_valid_phone_otp_logs_staff_in(client, make_user):
    user = make_user(is_staff=True)
    otp = _otp_for(user)

    response = client.post(
        _url(), {"phone": user.phone, "otp_code": otp.otp_code}
    )

    assert response.status_code == 200
    assert response.json()["details"] == "login successfuly"
    assert client.session["_auth_user_id"] == str(user.pk)


def test_wrong_code_returns_400(client, make_user):
    user = make_user(is_staff=True)
    otp = _otp_for(user)
    wrong = "000000" if otp.otp_code != "000000" else "111111"

    response = client.post(
        _url(), {"phone": user.phone, "otp_code": wrong}
    )

    assert response.status_code == 400
    assert response.json()["error"] == "Code is incurrect"


def test_expired_code_returns_400(client, make_user):
    user = make_user(is_staff=True)
    otp = _otp_for(user)
    otp.expired_at = timezone.now() - timedelta(minutes=1)
    otp.save(update_fields=["expired_at"])

    response = client.post(
        _url(), {"phone": user.phone, "otp_code": otp.otp_code}
    )

    assert response.status_code == 400
    assert response.json()["error"] == "Code is Expired"


def test_valid_email_otp_logs_staff_in(client, make_user):
    user = make_user(email="staff@example.com", is_staff=True)
    otp = _otp_for(user)

    response = client.post(
        _url(),
        {
            "login_method": "EMAIL",
            "email": user.email,
            "otp_code": otp.otp_code,
        },
    )

    assert response.status_code == 200
    assert response.json()["details"] == "login successfuly"
