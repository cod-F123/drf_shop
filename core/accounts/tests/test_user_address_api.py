import pytest
from django.urls import reverse

from accounts.models import AddressUser

pytestmark = pytest.mark.django_db


def _list_url():
    return reverse("accounts:api-v1:address-list")


def _detail_url(address):
    return reverse("accounts:api-v1:address-detail", args=[address.id])


class TestAddressListCreate:
    def test_requires_authentication(self, api_client):
        assert api_client.get(_list_url()).status_code == 401
        assert (
            api_client.post(
                _list_url(),
                {"title": "t", "address": "a", "zip_code": "1234567890"},
            ).status_code
            == 401
        )

    def test_list_returns_only_own_addresses(
        self, api_client, make_user, make_address
    ):
        owner = make_user()
        other = make_user()
        first = make_address(user=owner, title="first")
        second = make_address(user=owner, title="second")
        make_address(user=other, title="not-mine")

        api_client.force_authenticate(user=owner)
        response = api_client.get(_list_url())

        assert response.status_code == 200
        ids = {item["id"] for item in response.data}
        assert ids == {first.id, second.id}
        assert "not-mine" not in {item["title"] for item in response.data}

    def test_create_assigns_request_user(
        self, api_client, make_user
    ):
        owner = make_user()
        api_client.force_authenticate(user=owner)

        response = api_client.post(
            _list_url(),
            {
                "title": "office",
                "address": "some street",
                "zip_code": "0192945898",
            },
        )

        assert response.status_code == 201
        address = AddressUser.objects.get(id=response.data["id"])
        assert address.user_id == owner.id
        assert address.title == "office"
        assert address.zip_code == "0192945898"

    def test_create_missing_address_returns_400(
        self, api_client, make_user
    ):
        owner = make_user()
        api_client.force_authenticate(user=owner)

        response = api_client.post(
            _list_url(), {"title": "office", "zip_code": "1929458"}
        )

        assert response.status_code == 400
        assert "address" in response.data
        assert AddressUser.objects.count() == 0

    def test_create_too_long_zip_code_returns_400(
        self, api_client, make_user
    ):
        owner = make_user()
        api_client.force_authenticate(user=owner)

        response = api_client.post(
            _list_url(),
            {
                "title": "office",
                "address": "some street",
                "zip_code": "12345678901",
            },
        )

        assert response.status_code == 400
        assert "zip_code" in response.data


class TestAddressDetail:
    def test_retrieve_own_address(self, api_client, make_address):
        address = make_address(title="home")
        api_client.force_authenticate(user=address.user)

        response = api_client.get(_detail_url(address))

        assert response.status_code == 200
        assert response.data["id"] == address.id
        assert response.data["title"] == "home"

    def test_update_own_address_persists(self, api_client, make_address):
        address = make_address()
        api_client.force_authenticate(user=address.user)

        response = api_client.put(
            _detail_url(address),
            {
                "title": "updated",
                "address": "new street",
                "zip_code": "9876543210",
            },
        )

        assert response.status_code == 200
        address.refresh_from_db()
        assert address.title == "updated"
        assert address.address == "new street"
        assert address.zip_code == "9876543210"

    def test_delete_own_address(self, api_client, make_address):
        address = make_address()
        api_client.force_authenticate(user=address.user)

        response = api_client.delete(_detail_url(address))

        assert response.status_code == 204
        assert not AddressUser.objects.filter(id=address.id).exists()

    def test_detail_requires_authentication(self, api_client, make_address):
        address = make_address()

        assert api_client.get(_detail_url(address)).status_code == 401

    @pytest.mark.parametrize("method", ["get", "put", "delete"])
    def test_cannot_access_another_users_address(
        self, api_client, make_user, make_address, method
    ):
        owner = make_user()
        intruder = make_user()
        address = make_address(user=owner)
        api_client.force_authenticate(user=intruder)

        kwargs = {}
        if method == "put":
            kwargs["data"] = {
                "title": "hijacked",
                "address": "x",
                "zip_code": "1234567890",
            }

        response = getattr(api_client, method)(_detail_url(address), **kwargs)

        assert response.status_code == 404
        address.refresh_from_db()
        assert address.title == "home"
