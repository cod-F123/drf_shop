from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from accounts.models import AddressUser, User
from shop.models import Category, Comment, Product


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def make_user(db):
    counter = {"n": 0}

    def _make(**kwargs):
        counter["n"] += 1
        defaults = {"phone": f"0912{counter['n']:07d}"}
        defaults.update(kwargs)
        return User.objects.create(**defaults)

    return _make


@pytest.fixture
def user(make_user):
    return make_user()


@pytest.fixture
def verified_user(make_user):
    return make_user(is_verified=True)


@pytest.fixture
def make_category(db):
    counter = {"n": 0}

    def _make(**kwargs):
        counter["n"] += 1
        defaults = {"name": f"category-{counter['n']}"}
        defaults.update(kwargs)
        return Category.objects.create(**defaults)

    return _make


@pytest.fixture
def make_product(db, make_category):
    counter = {"n": 0}

    def _make(**kwargs):
        counter["n"] += 1
        if "category" not in kwargs:
            kwargs["category"] = make_category()
        defaults = {
            "title": f"product-{counter['n']}",
            "description": "<p>test description</p>",
            "image": "/media/upload/test/blob.png",
            "price": Decimal("1200"),
        }
        defaults.update(kwargs)
        return Product.objects.create(**defaults)

    return _make


@pytest.fixture
def product(make_product):
    return make_product()


@pytest.fixture
def make_address(db, make_user):
    def _make(**kwargs):
        if "user" not in kwargs:
            kwargs["user"] = make_user()
        defaults = {
            "title": "home",
            "address": "some street",
            "zip_code": "1234567890",
        }
        defaults.update(kwargs)
        return AddressUser.objects.create(**defaults)

    return _make


@pytest.fixture
def make_comment(db):
    def _make(**kwargs):
        defaults = {"content": "nice", "rating": 5}
        defaults.update(kwargs)
        return Comment.objects.create(**defaults)

    return _make


@pytest.fixture
def mock_send_otp(monkeypatch):
    """Prevent any real SMS/email delivery and record OTP dispatch calls."""
    calls = []

    def fake_send_otp(identifier, method, otp_code):
        calls.append(
            {"identifier": identifier, "method": method, "otp_code": otp_code}
        )

    from accounts.services.OTP import OTPService

    monkeypatch.setattr(OTPService, "send_otp", staticmethod(fake_send_otp))
    return calls
