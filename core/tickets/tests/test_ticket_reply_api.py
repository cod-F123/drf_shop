import re

import pytest
from django.urls import reverse

from tickets.models import TicketReply

pytestmark = pytest.mark.django_db


def _reply_url():
    return reverse("tickets:api-v1:create-reply-ticket")


def _detail_url(ticket):
    return reverse("tickets:api-v1:ticket-detail", args=[ticket.ticket_id])


class TestCreateReply:
    def test_requires_authentication(self, api_client, make_ticket):
        ticket = make_ticket()

        response = api_client.post(
            _reply_url(), {"ticket": ticket.id, "content": "hello"}
        )

        assert response.status_code == 401
        assert TicketReply.objects.count() == 0

    def test_creates_reply_assigns_sender_and_updates_step(
        self, api_client, verified_user, make_ticket
    ):
        ticket = make_ticket(creator=verified_user)
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _reply_url(), {"ticket": ticket.id, "content": "hello"}
        )

        assert response.status_code == 201
        data = response.data
        assert data["content"] == "hello"
        assert data["sender"]["id"] == verified_user.id
        assert data["is_systemReply"] is False
        assert re.match(
            r"^\d{4}/\d{2}/\d{2} \d{2}:\d{2}$", data["created_at"]
        )

        reply = TicketReply.objects.get(id=data["id"])
        assert reply.sender_id == verified_user.id
        assert reply.ticket_id == ticket.id
        ticket.refresh_from_db()
        assert ticket.step == "Pending"

    def test_reply_appears_in_ticket_detail(
        self, api_client, verified_user, make_ticket
    ):
        ticket = make_ticket(creator=verified_user)
        api_client.force_authenticate(user=verified_user)
        api_client.post(
            _reply_url(), {"ticket": ticket.id, "content": "hello"}
        )

        response = api_client.get(_detail_url(ticket))

        assert response.status_code == 200
        assert len(response.data["replies"]) == 1
        assert response.data["replies"][0]["content"] == "hello"

    def test_rejects_missing_content(
        self, api_client, verified_user, make_ticket
    ):
        ticket = make_ticket(creator=verified_user)
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(_reply_url(), {"ticket": ticket.id})

        assert response.status_code == 400
        assert "content" in response.data

    def test_rejects_empty_content(
        self, api_client, verified_user, make_ticket
    ):
        ticket = make_ticket(creator=verified_user)
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _reply_url(), {"ticket": ticket.id, "content": ""}
        )

        assert response.status_code == 400
        assert "content" in response.data

    def test_rejects_missing_ticket(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(_reply_url(), {"content": "hello"})

        assert response.status_code == 400
        assert "ticket" in response.data

    def test_rejects_nonexistent_ticket(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _reply_url(), {"ticket": 999999, "content": "hello"}
        )

        assert response.status_code == 400
        assert "ticket" in response.data

    def test_cannot_reply_to_another_users_ticket(
        self, api_client, make_user, make_ticket
    ):
        ticket = make_ticket(creator=make_user())
        intruder = make_user()
        api_client.force_authenticate(user=intruder)

        response = api_client.post(
            _reply_url(), {"ticket": ticket.id, "content": "hello"}
        )

        assert response.status_code == 400
        assert "ticket" in response.data
        assert TicketReply.objects.count() == 0

    def test_is_system_reply_is_read_only(
        self, api_client, verified_user, make_ticket
    ):
        ticket = make_ticket(creator=verified_user)
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _reply_url(),
            {"ticket": ticket.id, "content": "hello", "is_systemReply": True},
        )

        assert response.status_code == 201
        assert response.data["is_systemReply"] is False
        ticket.refresh_from_db()
        assert ticket.step == "Pending"

    def test_closed_ticket_currently_accepts_replies(
        self, api_client, verified_user, make_ticket
    ):
        ticket = make_ticket(creator=verified_user, status="Close")
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _reply_url(), {"ticket": ticket.id, "content": "hello"}
        )

        assert response.status_code == 201
        ticket.refresh_from_db()
        assert ticket.status == "Close"
