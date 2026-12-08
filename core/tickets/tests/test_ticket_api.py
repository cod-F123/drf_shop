import pytest
from django.urls import reverse

from tickets.models import Ticket

pytestmark = pytest.mark.django_db


def _list_url():
    return reverse("tickets:api-v1:ticket-list")


def _detail_url(ticket):
    return reverse("tickets:api-v1:ticket-detail", args=[ticket.ticket_id])


class TestTicketCreate:
    def test_requires_authentication(self, api_client):
        response = api_client.post(
            _list_url(), {"title": "Help", "content": "Need help"}
        )

        assert response.status_code == 401
        assert Ticket.objects.count() == 0

    def test_creates_ticket_assigns_creator_and_defaults(
        self, api_client, verified_user
    ):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(),
            {"title": "Help", "content": "Need help", "priority": "High"},
        )

        assert response.status_code == 201
        data = response.data
        assert data["ticket_id"].isdigit()
        assert len(data["ticket_id"]) == 7
        assert data["title"] == "Help"
        assert data["status"] == "Open"
        assert data["step"] == "Pending"
        assert data["priority"] == "High"
        assert data["creator"]["id"] == verified_user.id
        assert "content" not in data
        assert "replies" not in data

        ticket = Ticket.objects.get(ticket_id=data["ticket_id"])
        assert ticket.creator_id == verified_user.id
        assert ticket.content == "Need help"

    def test_rejects_invalid_priority(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(),
            {"title": "Help", "content": "Need help", "priority": "Urgent"},
        )

        assert response.status_code == 400
        assert "priority" in response.data

    def test_rejects_missing_title(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(_list_url(), {"content": "Need help"})

        assert response.status_code == 400
        assert "title" in response.data

    def test_rejects_empty_content(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(), {"title": "Help", "content": ""}
        )

        assert response.status_code == 400
        assert "content" in response.data

    def test_rejects_title_longer_than_100(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(), {"title": "x" * 101, "content": "Need help"}
        )

        assert response.status_code == 400
        assert "title" in response.data

    def test_ignores_read_only_fields(self, api_client, verified_user):
        api_client.force_authenticate(user=verified_user)

        response = api_client.post(
            _list_url(),
            {
                "title": "Help",
                "content": "Need help",
                "status": "Close",
                "step": "Answered",
                "ticket_id": "client-supplied",
            },
        )

        assert response.status_code == 201
        assert response.data["status"] == "Open"
        assert response.data["step"] == "Pending"
        assert response.data["ticket_id"] != "client-supplied"
        assert len(response.data["ticket_id"]) == 7


class TestTicketRead:
    def test_list_returns_only_own_tickets(
        self, api_client, make_user, make_ticket
    ):
        owner = make_user()
        other = make_user()
        mine = [make_ticket(creator=owner), make_ticket(creator=owner)]
        make_ticket(creator=other)
        api_client.force_authenticate(user=owner)

        response = api_client.get(_list_url())

        assert response.status_code == 200
        returned = {item["ticket_id"] for item in response.data}
        assert returned == {ticket.ticket_id for ticket in mine}

    def test_list_omits_content_and_replies(
        self, api_client, make_ticket, make_ticket_reply
    ):
        ticket = make_ticket()
        make_ticket_reply(ticket=ticket, sender=ticket.creator, content="reply")
        api_client.force_authenticate(user=ticket.creator)

        item = api_client.get(_list_url()).data[0]

        assert "content" not in item
        assert "replies" not in item
        assert item["ticket_id"] == ticket.ticket_id

    def test_retrieve_own_ticket_includes_content_and_replies(
        self, api_client, make_ticket, make_ticket_reply
    ):
        ticket = make_ticket(content="Full content")
        make_ticket_reply(
            ticket=ticket, sender=ticket.creator, content="First reply"
        )
        api_client.force_authenticate(user=ticket.creator)

        response = api_client.get(_detail_url(ticket))

        assert response.status_code == 200
        assert response.data["content"] == "Full content"
        assert len(response.data["replies"]) == 1
        assert response.data["replies"][0]["content"] == "First reply"
        assert response.data["replies"][0]["sender"]["id"] == ticket.creator.id

    def test_cannot_retrieve_another_users_ticket(
        self, api_client, make_user, make_ticket
    ):
        ticket = make_ticket(creator=make_user())
        api_client.force_authenticate(user=make_user())

        response = api_client.get(_detail_url(ticket))

        assert response.status_code == 404

    def test_staff_cannot_access_another_users_ticket_via_api(
        self, api_client, make_user, make_ticket
    ):
        ticket = make_ticket(creator=make_user())
        staff = make_user(is_staff=True)
        api_client.force_authenticate(user=staff)

        response = api_client.get(_detail_url(ticket))

        assert response.status_code == 404

    def test_detail_requires_authentication(self, api_client, make_ticket):
        ticket = make_ticket()

        assert api_client.get(_detail_url(ticket)).status_code == 401

    @pytest.mark.parametrize("method", ["put", "patch", "delete"])
    def test_update_and_delete_not_allowed(
        self, api_client, make_ticket, method
    ):
        ticket = make_ticket()
        api_client.force_authenticate(user=ticket.creator)

        response = getattr(api_client, method)(
            _detail_url(ticket), {"status": "Close"}
        )

        assert response.status_code == 405

    def test_ticket_ids_are_unique(self, make_ticket):
        first = make_ticket()
        second = make_ticket()

        assert first.ticket_id != second.ticket_id
