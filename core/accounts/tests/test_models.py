from datetime import timedelta

import pytest
from django.utils import timezone

from accounts.models import OtpCode, Profile, User

pytestmark = pytest.mark.django_db


class TestUserManager:
    def test_create_user_requires_phone(self):
        with pytest.raises(ValueError):
            User.objects.create_user(phone="")

    def test_create_user_hashes_password(self):
        user = User.objects.create_user(
            phone="09123456789", password="secret123"
        )

        assert user.check_password("secret123")
        assert user.password != "secret123"

    def test_create_superuser_sets_required_flags(self):
        user = User.objects.create_superuser(
            phone="09123456789", password="secret123"
        )

        assert user.is_staff is True
        assert user.is_superuser is True
        assert user.is_verified is True

    def test_create_superuser_rejects_non_staff(self):
        with pytest.raises(ValueError):
            User.objects.create_superuser(
                phone="09123456789", password="secret123", is_staff=False
            )

    def test_create_superuser_rejects_non_superuser(self):
        with pytest.raises(ValueError):
            User.objects.create_superuser(
                phone="09123456789",
                password="secret123",
                is_superuser=False,
            )


class TestUserModel:
    def test_profile_created_by_signal(self, make_user):
        user = make_user()

        assert Profile.objects.filter(user=user).exists()
        assert user.profile.full_name is None

    def test_str_prefers_phone(self, make_user):
        user = make_user(phone="09123456789", email="a@b.com")

        assert str(user) == "09123456789"

    def test_str_falls_back_to_email(self, make_user):
        user = make_user(phone=None, email="a@b.com")

        assert str(user) == "a@b.com"


class TestOtpCodeModel:
    def test_generates_six_digit_code_and_expiry(self, make_user):
        user = make_user()

        otp = OtpCode.objects.create(user=user)
        otp.refresh_from_db()

        assert otp.otp_code.isdigit()
        assert len(otp.otp_code) == 6
        assert otp.expired_at > timezone.now()
        assert otp.expired_at <= timezone.now() + timedelta(minutes=2, seconds=5)

    def test_is_expired_false_for_fresh_code(self, make_user):
        otp = OtpCode.objects.create(user=make_user())

        assert otp.is_expired is False

    def test_is_expired_true_for_past_expiry(self, make_user):
        otp = OtpCode.objects.create(user=make_user())
        otp.expired_at = timezone.now() - timedelta(seconds=1)
        otp.save(update_fields=["expired_at"])

        assert otp.is_expired is True
