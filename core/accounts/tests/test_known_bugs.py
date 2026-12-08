import pytest
from django.urls import reverse

from accounts.models import OtpCode

pytestmark = pytest.mark.django_db


@pytest.mark.xfail(
    strict=True,
    reason=(
        "BUG: LoginWithOtpApiView resolves the user via "
        "User.objects.get(phone=validated_data.get('phone')), so email "
        "logins for a user that also has a phone raise DoesNotExist."
    ),
)
def test_email_login_for_user_with_phone(api_client, make_user):
    user = make_user(
        phone="09123456789", email="user@example.com", is_verified=False
    )
    otp = OtpCode.objects.create(user=user)
    otp.refresh_from_db()

    response = api_client.post(
        reverse("accounts:api-v1:login-otp"),
        {"email": user.email, "otp_code": otp.otp_code},
    )

    assert response.status_code == 200


@pytest.mark.xfail(
    strict=True,
    reason=(
        "BUG: same phone=None lookup makes email login raise "
        "MultipleObjectsReturned when more than one email-only user exists."
    ),
)
def test_email_login_with_multiple_email_only_users(api_client, make_user):
    user = make_user(
        phone=None, email="first@example.com", is_verified=False
    )
    make_user(phone=None, email="second@example.com", is_verified=False)
    otp = OtpCode.objects.create(user=user)
    otp.refresh_from_db()

    response = api_client.post(
        reverse("accounts:api-v1:login-otp"),
        {"email": user.email, "otp_code": otp.otp_code},
    )

    assert response.status_code == 200


@pytest.mark.xfail(
    strict=True,
    reason=(
        "BUG: a successfully used OTP is never invalidated, so the same code "
        "can be replayed until it expires."
    ),
)
def test_otp_cannot_be_reused(api_client, make_user):
    user = make_user(phone="09123456789", is_verified=False)
    otp = OtpCode.objects.create(user=user)
    otp.refresh_from_db()
    payload = {"phone": user.phone, "otp_code": otp.otp_code}

    first = api_client.post(reverse("accounts:api-v1:login-otp"), payload)
    second = api_client.post(reverse("accounts:api-v1:login-otp"), payload)

    assert first.status_code == 200
    assert second.status_code == 400


@pytest.mark.xfail(
    strict=True,
    reason=(
        "BUG: UserInfoSerailzier.update only writes full_name when it is "
        "truthy, so an empty value cannot clear the stored name."
    ),
)
def test_full_name_can_be_cleared(api_client, make_user):
    user = make_user(is_verified=True)
    user.profile.full_name = "Ali"
    user.profile.save()
    api_client.force_authenticate(user=user)

    response = api_client.put(
        reverse("accounts:api-v1:user-info"), {"full_name": ""}
    )

    assert response.status_code == 200
    user.profile.refresh_from_db()
    assert user.profile.full_name in (None, "")


@pytest.mark.xfail(
    strict=True,
    reason=(
        "BUG: staff_login email branch references the undefined `phone` "
        "variable when the user is missing or not staff, raising NameError."
    ),
)
def test_staff_email_login_unknown_user_returns_400(client):
    response = client.post(
        reverse("accounts:staff_login"),
        {
            "login_method": "EMAIL",
            "email": "nobody@example.com",
            "otp_code": "123456",
        },
    )

    assert response.status_code == 400
