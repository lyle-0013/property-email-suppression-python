from property_mail import EmailReceipt
from suppression_service import InspectionReminder, send_inspection_reminder


class FakeMail:
    def __init__(self) -> None:
        self.sent = []

    def suppression_check(self, email: str) -> bool:
        return email == "bounced@example.com"

    def send(self, to: str, subject: str, body: str) -> EmailReceipt:
        self.sent.append((to, subject, body))
        return EmailReceipt("message-1")


def test_hard_bounce_recipient_does_not_receive_inspection_reminder() -> None:
    mail = FakeMail()
    reminder = InspectionReminder("inspection-1", "bounced@example.com", "2026-11-04")

    result = send_inspection_reminder(mail, reminder)

    assert result is None
    assert mail.sent == []

