import pytest

pytestmark = pytest.mark.django_db


class TestTicketModel:
    def test_generates_seven_digit_ticket_id(self, make_ticket):
        ticket = make_ticket()

        assert ticket.ticket_id.isdigit()
        assert len(ticket.ticket_id) == 7

    def test_preserves_provided_ticket_id(self, make_ticket):
        ticket = make_ticket(ticket_id="1234567")

        assert ticket.ticket_id == "1234567"

    def test_defaults(self, make_ticket):
        ticket = make_ticket()

        assert ticket.status == "Open"
        assert ticket.step == "Pending"
        assert ticket.priority == "Medium"

    def test_str_returns_title(self, make_ticket):
        assert str(make_ticket(title="My issue")) == "My issue"


class TestTicketReplySignal:
    def test_user_reply_sets_step_pending(
        self, make_ticket, make_ticket_reply
    ):
        ticket = make_ticket(step="Answered")

        make_ticket_reply(
            ticket=ticket, sender=ticket.creator, content="user reply"
        )

        ticket.refresh_from_db()
        assert ticket.step == "Pending"

    def test_system_reply_sets_step_answered(
        self, make_ticket, make_ticket_reply
    ):
        ticket = make_ticket(step="Pending")

        make_ticket_reply(
            ticket=ticket,
            sender=ticket.creator,
            content="system reply",
            is_systemReply=True,
        )

        ticket.refresh_from_db()
        assert ticket.step == "Answered"

    def test_reply_str_returns_ticket_id(self, make_ticket, make_ticket_reply):
        ticket = make_ticket()
        reply = make_ticket_reply(
            ticket=ticket, sender=ticket.creator, content="reply"
        )

        assert str(reply) == ticket.ticket_id
