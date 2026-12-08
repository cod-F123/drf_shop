from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

pytestmark = pytest.mark.django_db


class TestOrderModel:
    def test_generates_seven_digit_order_id(self, make_order):
        order = make_order()

        assert order.order_id.isdigit()
        assert len(order.order_id) == 7

    def test_preserves_provided_order_id(self, make_order):
        order = make_order(order_id="1234567")

        assert order.order_id == "1234567"

    def test_pending_order_has_no_timestamps(self, make_order):
        order = make_order()

        assert order.payed_at is None
        assert order.sent_at is None

    def test_payed_status_sets_payed_at(self, make_order):
        order = make_order()
        order.status = "Payed"
        order.save()
        order.refresh_from_db()

        assert order.payed_at is not None
        assert order.sent_at is None

    def test_sent_status_sets_sent_at(self, make_order):
        order = make_order()
        order.status = "Sent"
        order.save()
        order.refresh_from_db()

        assert order.sent_at is not None

    def test_payed_at_is_not_overwritten(self, make_order):
        fixed = timezone.now() - timedelta(days=1)
        order = make_order(status="Payed", payed_at=fixed)

        order.status = "Payed"
        order.save()
        order.refresh_from_db()

        assert order.payed_at == fixed

    def test_str_returns_user_phone(self, make_order):
        order = make_order()

        assert str(order) == order.user.phone


class TestOrderItemSignal:
    def test_calculates_amount_updates_stock_and_total(
        self, make_order, make_order_item, make_product
    ):
        product = make_product(stock=10, price=Decimal("1200"))
        order = make_order()

        item = make_order_item(order=order, product=product, quantity=2)

        item.refresh_from_db()
        order.refresh_from_db()
        product.refresh_from_db()
        assert item.amount == Decimal("2400")
        assert order.total_amount == Decimal("2400")
        assert product.stock == 8

    def test_uses_discounted_price(
        self, make_order, make_order_item, make_product
    ):
        product = make_product(
            stock=10, price=Decimal("1000"), discount=Decimal("10")
        )
        order = make_order()

        item = make_order_item(order=order, product=product, quantity=2)

        item.refresh_from_db()
        assert item.amount == Decimal("1800")

    def test_accumulates_multiple_items(
        self, make_order, make_order_item, make_product
    ):
        first = make_product(stock=10, price=Decimal("100"))
        second = make_product(stock=10, price=Decimal("300"))
        order = make_order()

        make_order_item(order=order, product=first, quantity=2)
        make_order_item(order=order, product=second, quantity=1)

        order.refresh_from_db()
        assert order.total_amount == Decimal("500")

    def test_decrements_stock_for_repeated_product(
        self, make_order, make_order_item, make_product
    ):
        product = make_product(stock=5, price=Decimal("100"))
        order = make_order()

        make_order_item(order=order, product=product, quantity=2)
        make_order_item(order=order, product=product, quantity=2)

        product.refresh_from_db()
        order.refresh_from_db()
        assert product.stock == 1
        assert order.total_amount == Decimal("400")

    def test_item_str(self, make_order, make_order_item, make_product):
        product = make_product(stock=10, title="Widget")
        order = make_order()
        item = make_order_item(order=order, product=product)

        assert str(item) == f"{order.order_id} - Widget"
