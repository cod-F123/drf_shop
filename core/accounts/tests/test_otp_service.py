from datetime import timedelta

import pytest
from django.utils import timezone

from accounts.models import OtpCode
from accounts.services.OTP import OTPService

pytestmark = pytest.mark.django_db


class TestSendOtp:
    def test_email_method_calls_send_email(self, monkeypatch):
        calls = []
        monkeypatch.setattr(
            "accounts.services.OTP.send_email",
            lambda *args: calls.append(args),
        )

        OTPService.send_otp("user@example.com", "email", "123456")

        assert calls == [
            (
                "emails/otp_verification.tpl",
                {"user_name": "user@example.com", "otp_code": "123456"},
                ["user@example.com"],
            )
        ]

    def test_phone_method_does_not_send_email(self, monkeypatch):
        calls = []
        monkeypatch.setattr(
            "accounts.services.OTP.send_email",
            lambda *args: calls.append(args),
        )

        OTPService.send_otp("09123456789", "phone", "123456")

        assert calls == []

    def test_invalid_method_raises(self):
        with pytest.raises(ValueError):
            OTPService.send_otp("x", "sms", "123456")


class TestVerifyOtp:
    def _create_otp(self, make_user, **kwargs):
        user = make_user()
        otp = OtpCode.objects.create(user=user, **kwargs)
        otp.refresh_from_db()
        return user, otp

    def test_valid_code_returns_ok(self, make_user):
        user, otp = self._create_otp(make_user)

        result = OTPService.verify_otp(user.phone, "phone", otp.otp_code)

        assert result == {"status": "ok", "error": {}}

    def test_missing_code_returns_not_found(self, make_user):
        user = make_user()

        result = OTPService.verify_otp(user.phone, "phone", "123456")

        assert result["status"] == "bad"
        assert result["error"] == {"otp_code": "otp code not found"}

    def test_expired_code_returns_expired_error(self, make_user):
        user, otp = self._create_otp(make_user)
        otp.expired_at = timezone.now() - timedelta(minutes=1)
        otp.save(update_fields=["expired_at"])

        result = OTPService.verify_otp(user.phone, "phone", otp.otp_code)

        assert result["status"] == "bad"
        assert result["error"] == {"otp_code": "code expired"}

    def test_wrong_code_decrements_attempts(self, make_user):
        user, otp = self._create_otp(make_user)
        wrong = "000000" if otp.otp_code != "000000" else "111111"

        result = OTPService.verify_otp(user.phone, "phone", wrong)

        assert result["status"] == "bad"
        assert result["error"] == {"otp_code": "invalid code"}
        otp.refresh_from_db()
        assert otp.can_try_times == 2

    def test_locked_out_when_attempts_exhausted(self, make_user):
        user, otp = self._create_otp(make_user, can_try_times=0)

        result = OTPService.verify_otp(user.phone, "phone", otp.otp_code)

        assert result["status"] == "bad"
        assert result["error"] == {"otp_code": "code expired"}

    def test_email_lookup(self, make_user):
        user = make_user(email="user@example.com")
        otp = OtpCode.objects.create(user=user)
        otp.refresh_from_db()

        result = OTPService.verify_otp(
            "user@example.com", "email", otp.otp_code
        )

        assert result == {"status": "ok", "error": {}}

    def test_invalid_method_raises(self, make_user):
        user = make_user()

        with pytest.raises(ValueError):
            OTPService.verify_otp(user.phone, "sms", "123456")
