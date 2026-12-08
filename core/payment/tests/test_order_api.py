from decimal import Decimal

import pytest
from django.urls import reverse

from payment.models import Order

pytestmark = pytest.mark.django_db


def _list_url():
    return reverse("payment:api-v1:order-list")


def _detail_url(order):
    return reverse("payment:api-v1:order-detail", args=[order.order_id])


def _payload(*items):
    return {"items": list(items)}


class TestOrderCreate:
    def test_requires_authentication(self, api_client, product):
        response = api_client.post(
            _list_url(), _payload({"product": product.id, "quantity": 1}),
            format="json",
        )

        assert response.status_code == 401
        assert Order.objects.count() == 0

    def test_creates_order_with_single_item(
        self, api_client, verified_user, make_product
    ):
        product = make_product(stock=10, price=Decimal("1200"))
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(), _payload({"product": product.id, "quantity": 2}),
            format="json",
        )

        assert response.status_code == 201
        data = response.data
        assert data["order_id"].isdigit()
        assert len(data["order_id"]) == 7
        assert data["status"] == "Pending"
        assert Decimal(data["total_amount"]) == Decimal("2400")
        assert len(data["items"]) == 1
        assert data["items"][0]["quantity"] == 2
        assert Decimal(data["items"][0]["amount"]) == Decimal("2400")
        assert data["items"][0]["product"]["id"] == product.id

        order = Order.objects.get(order_id=data["order_id"])
        assert order.user_id == verified_user.id
        assert order.total_amount == Decimal("2400")
        item = order.items.get()
        assert item.product_id == product.id
        assert item.quantity == 2
        assert item.amount == Decimal("2400")
        product.refresh_from_db()
        assert product.stock == 8

    def test_uses_discounted_price(
        self, api_client, verified_user, make_product
    ):
        product = make_product(
            stock=10, price=Decimal("1000"), discount=Decimal("10")
        )
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(), _payload({"product": product.id, "quantity": 2}),
            format="json",
        )

        assert response.status_code == 201
        assert Decimal(response.data["total_amount"]) == Decimal("1800")
        assert Decimal(response.data["items"][0]["amount"]) == Decimal("1800")

    def test_sums_multiple_items(
        self, api_client, verified_user, make_product
    ):
        first = make_product(stock=10, price=Decimal("100"))
        second = make_product(stock=10, price=Decimal("300"))
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(),
            _payload(
                {"product": first.id, "quantity": 2},
                {"product": second.id, "quantity": 1},
            ),
            format="json",
        )

        assert response.status_code == 201
        assert Decimal(response.data["total_amount"]) == Decimal("500")
        assert len(response.data["items"]) == 2
        first.refresh_from_db()
        second.refresh_from_db()
        assert first.stock == 8
        assert second.stock == 9

    def test_allows_buying_entire_stock(
        self, api_client, verified_user, make_product
    ):
        product = make_product(stock=2, price=Decimal("500"))
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(), _payload({"product": product.id, "quantity": 2}),
            format="json",
        )

        assert response.status_code == 201
        product.refresh_from_db()
        assert product.stock == 0

    def test_rejects_insufficient_stock(
        self, api_client, verified_user, make_product
    ):
        product = make_product(stock=2)
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(), _payload({"product": product.id, "quantity": 3}),
            format="json",
        )

        assert response.status_code == 400
        assert "product" in response.data["items"][0]
        assert Order.objects.count() == 0

    def test_rejects_duplicate_items_exceeding_stock(
        self, api_client, verified_user, make_product
    ):
        product = make_product(stock=5, price=Decimal("100"))
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(),
            _payload(
                {"product": product.id, "quantity": 3},
                {"product": product.id, "quantity": 3},
            ),
            format="json",
        )

        assert response.status_code == 400
        assert "items" in response.data
        assert Order.objects.count() == 0
        product.refresh_from_db()
        assert product.stock == 5

    def test_decrements_stock_for_repeated_product(
        self, api_client, verified_user, make_product
    ):
        product = make_product(stock=5, price=Decimal("100"))
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(),
            _payload(
                {"product": product.id, "quantity": 2},
                {"product": product.id, "quantity": 2},
            ),
            format="json",
        )

        assert response.status_code == 201
        assert Decimal(response.data["total_amount"]) == Decimal("400")
        product.refresh_from_db()
        assert product.stock == 1

    @pytest.mark.parametrize("quantity", [0, -1])
    def test_rejects_non_positive_quantity(
        self, api_client, verified_user, make_product, quantity
    ):
        product = make_product(stock=10)
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(), _payload({"product": product.id, "quantity": quantity}),
            format="json",
        )

        assert response.status_code == 400
        assert "quantity" in response.data["items"][0]
        assert Order.objects.count() == 0

    def test_defaults_quantity_to_one(
        self, api_client, verified_user, make_product
    ):
        product = make_product(stock=10, price=Decimal("700"))
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(), _payload({"product": product.id}),
            format="json",
        )

        assert response.status_code == 201
        assert response.data["items"][0]["quantity"] == 1
        assert Decimal(response.data["total_amount"]) == Decimal("700")
        product.refresh_from_db()
        assert product.stock == 9

    def test_rejects_empty_items(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(_list_url(), _payload())

        assert response.status_code == 400
        assert Order.objects.count() == 0

    def test_rejects_missing_items(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(_list_url(), {}, format="json")

        assert response.status_code == 400
        assert "items" in response.data

    def test_rejects_nonexistent_product(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(), _payload({"product": 999999, "quantity": 1}),
            format="json",
        )

        assert response.status_code == 400
        assert "product" in str(response.data)
        assert Order.objects.count() == 0

    def test_ignores_read_only_fields(
        self, api_client, verified_user, make_product
    ):
        product = make_product(stock=10, price=Decimal("100"))
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(),
            {
                "items": [{"product": product.id, "quantity": 1}],
                "status": "Payed",
                "total_amount": 999,
                "order_id": "client-supplied",
            },
            format="json",
        )

        assert response.status_code == 201
        assert response.data["status"] == "Pending"
        assert Decimal(response.data["total_amount"]) == Decimal("100")
        assert response.data["order_id"] != "client-supplied"
        assert len(response.data["order_id"]) == 7


class TestOrderRead:
    def test_list_returns_only_own_orders(
        self, api_client, make_user, make_order
    ):
        owner = make_user()
        other = make_user()
        mine = [make_order(user=owner), make_order(user=owner)]
        make_order(user=other)
        api_client.force_authenticate(user=owner)

        response = api_client.get(_list_url())

        assert response.status_code == 200
        returned = {item["order_id"] for item in response.data}
        assert returned == {order.order_id for order in mine}

    def test_retrieve_own_order(
        self, api_client, verified_user, make_product
    ):
        product = make_product(stock=10, price=Decimal("100"))
        api_client.force_authenticate(user=verified_user)
        created = api_client.post(
            _list_url(), _payload({"product": product.id, "quantity": 1}),
            format="json",
        )
        order_id = created.data["order_id"]

        response = api_client.get(
            reverse("payment:api-v1:order-detail", args=[order_id])
        )

        assert response.status_code == 200
        assert response.data["order_id"] == order_id
        assert len(response.data["items"]) == 1

    def test_cannot_retrieve_another_users_order(
        self, api_client, make_user, make_order
    ):
        other = make_user()
        order = make_order(user=other)
        api_client.force_authenticate(user=make_user())

        response = api_client.get(_detail_url(order))

        assert response.status_code == 404

    def test_detail_requires_authentication(self, api_client, make_order):
        order = make_order()

        assert api_client.get(_detail_url(order)).status_code == 401

    @pytest.mark.parametrize("method", ["put", "patch", "delete"])
    def test_update_and_delete_not_allowed(
        self, api_client, verified_user, make_order, method
    ):
        order = make_order(user=verified_user)
        api_client.force_authenticate(user=verified_user)

        response = getattr(api_client, method)(
            _detail_url(order), {"status": "Payed"}
        )

        assert response.status_code == 405
