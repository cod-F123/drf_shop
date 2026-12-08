from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from accounts.models import OtpCode, User

pytestmark = pytest.mark.django_db


def _send_code_url():
    return reverse("accounts:api-v1:send-verify-code")


def _login_url():
    return reverse("accounts:api-v1:login-otp")


def _user_info_url():
    return reverse("accounts:api-v1:user-info")


def _wrong_code(otp):
    return "000000" if otp.otp_code != "000000" else "111111"


class TestSendVerifyCode:
    def test_creates_user_and_otp_and_returns_message(
        self, api_client, mock_send_otp
    ):
        response = api_client.post(_send_code_url(), {"phone": "09123456789"})

        assert response.status_code == 201
        assert response.data == {"msg": "code sended"}
        assert "otp_code" not in response.data

        user = User.objects.get(phone="09123456789")
        otp = OtpCode.objects.get(user=user)
        otp.refresh_from_db()

        assert otp.otp_code.isdigit()
        assert len(otp.otp_code) == 6
        assert otp.expired_at > timezone.now()

        assert len(mock_send_otp) == 1
        assert mock_send_otp[0]["identifier"] == "09123456789"
        assert mock_send_otp[0]["method"] == "phone"
        assert str(mock_send_otp[0]["otp_code"]) == otp.otp_code

    def test_reuses_existing_user(self, api_client, make_user, mock_send_otp):
        user = make_user(phone="09123456789")

        response = api_client.post(_send_code_url(), {"phone": "09123456789"})

        assert response.status_code == 201
        assert User.objects.filter(phone="09123456789").count() == 1
        assert OtpCode.objects.filter(user=user).count() == 1

    def test_rejects_second_request_while_otp_is_active(
        self, api_client, make_user, mock_send_otp
    ):
        user = make_user(phone="09123456789")
        OtpCode.objects.create(user=user)

        response = api_client.post(_send_code_url(), {"phone": "09123456789"})

        assert response.status_code == 400
        assert "otp before sended" in str(response.data)
        assert OtpCode.objects.filter(user=user).count() == 1
        assert mock_send_otp == []

    def test_allows_new_request_after_previous_otp_expired(
        self, api_client, make_user, mock_send_otp
    ):
        user = make_user(phone="09123456789")
        otp = OtpCode.objects.create(user=user)
        otp.expired_at = timezone.now() - timedelta(minutes=1)
        otp.save(update_fields=["expired_at"])

        response = api_client.post(_send_code_url(), {"phone": "09123456789"})

        assert response.status_code == 201
        assert OtpCode.objects.filter(user=user).count() == 2

    @pytest.mark.parametrize(
        "payload",
        [
            {"phone": "923456789"},
            {"phone": "12345678901"},
            {"phone": "0912345678x"},
            {},
        ],
    )
    def test_rejects_invalid_identifier(
        self, api_client, payload, mock_send_otp
    ):
        response = api_client.post(_send_code_url(), payload)

        assert response.status_code == 400
        assert OtpCode.objects.count() == 0
        assert mock_send_otp == []

    def test_creates_user_and_dispatches_email(self, api_client, mock_send_otp):
        response = api_client.post(
            _send_code_url(), {"email": "new-user@example.com"}
        )

        assert response.status_code == 201
        user = User.objects.get(email="new-user@example.com")
        assert OtpCode.objects.filter(user=user).count() == 1
        assert mock_send_otp[0]["identifier"] == "new-user@example.com"
        assert mock_send_otp[0]["method"] == "email"


class TestLoginWithOtp:
    def test_valid_code_returns_tokens_and_verifies_user(
        self, api_client, make_user
    ):
        user = make_user(phone="09123456789", is_verified=False)
        otp = OtpCode.objects.create(user=user)
        otp.refresh_from_db()

        response = api_client.post(
            _login_url(), {"phone": user.phone, "otp_code": otp.otp_code}
        )

        assert response.status_code == 200
        assert set(response.data) == {"access", "refresh"}
        assert response.data["access"]
        assert response.data["refresh"]

        user.refresh_from_db()
        assert user.is_verified is True

    def test_expired_code_returns_400(self, api_client, make_user):
        user = make_user(phone="09123456789", is_verified=False)
        otp = OtpCode.objects.create(user=user)
        otp.expired_at = timezone.now() - timedelta(minutes=1)
        otp.save(update_fields=["expired_at"])

        response = api_client.post(
            _login_url(), {"phone": user.phone, "otp_code": otp.otp_code}
        )

        assert response.status_code == 400
        assert "otp_code" in response.data["details"]
        user.refresh_from_db()
        assert user.is_verified is False

    def test_invalid_code_returns_400_and_decrements_attempts(
        self, api_client, make_user
    ):
        user = make_user(phone="09123456789", is_verified=False)
        otp = OtpCode.objects.create(user=user)
        otp.refresh_from_db()

        response = api_client.post(
            _login_url(), {"phone": user.phone, "otp_code": _wrong_code(otp)}
        )

        assert response.status_code == 400
        otp.refresh_from_db()
        assert otp.can_try_times == 2
        user.refresh_from_db()
        assert user.is_verified is False

    def test_locks_out_after_max_attempts(self, api_client, make_user):
        user = make_user(phone="09123456789", is_verified=False)
        otp = OtpCode.objects.create(user=user)
        otp.refresh_from_db()
        wrong = _wrong_code(otp)

        for _ in range(3):
            response = api_client.post(
                _login_url(), {"phone": user.phone, "otp_code": wrong}
            )
            assert response.status_code == 400

        otp.refresh_from_db()
        assert otp.can_try_times == 0

        response = api_client.post(
            _login_url(), {"phone": user.phone, "otp_code": otp.otp_code}
        )
        assert response.status_code == 400

    def test_missing_otp_returns_400(self, api_client, make_user):
        user = make_user(phone="09123456789")

        response = api_client.post(
            _login_url(), {"phone": user.phone, "otp_code": "123456"}
        )

        assert response.status_code == 400
        assert "otp_code" in response.data["details"]

    def test_missing_identifier_returns_400(self, api_client):
        response = api_client.post(_login_url(), {"otp_code": "123456"})

        assert response.status_code == 400
        assert "error" in response.data["details"]

    def test_unknown_phone_returns_400(self, api_client):
        response = api_client.post(
            _login_url(), {"phone": "09129999999", "otp_code": "123456"}
        )

        assert response.status_code == 400


class TestUserInfoApi:
    def test_requires_authentication(self, api_client):
        response = api_client.get(_user_info_url())

        assert response.status_code == 401

    def test_returns_user_payload(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.get(_user_info_url())

        assert response.status_code == 200
        assert response.data["id"] == verified_user.id
        assert response.data["email"] == verified_user.email
        assert response.data["full_name"] == verified_user.profile.full_name

    def test_update_email_persists(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.put(
            _user_info_url(), {"email": "updated@example.com"}
        )

        assert response.status_code == 200
        verified_user.refresh_from_db()
        assert verified_user.email == "updated@example.com"
        assert response.data["email"] == "updated@example.com"

    def test_update_full_name_persists(self, api_client, verified_user):
        fresh_user = User.objects.get(pk=verified_user.pk)
        api_client.force_authenticate(user=fresh_user)

        response = api_client.put(_user_info_url(), {"full_name": "Ali Reza"})

        assert response.status_code == 200
        verified_user.profile.refresh_from_db()
        assert verified_user.profile.full_name == "Ali Reza"
        assert response.data["full_name"] == "Ali Reza"

    def test_invalid_email_returns_400(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.put(
            _user_info_url(), {"email": "test_update_info.test.com"}
        )

        assert response.status_code == 400
        assert "email" in response.data

    def test_update_requires_authentication(self, api_client):
        response = api_client.put(_user_info_url(), {"email": "x@example.com"})

        assert response.status_code == 401
