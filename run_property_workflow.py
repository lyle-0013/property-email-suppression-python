import os

from property_mail import PropertyMail
from suppression_service import InspectionReminder, send_inspection_reminder


def main() -> None:
    mail = PropertyMail()
    bounced = os.environ.get("BOUNCED_TENANT_EMAIL", "tenant@example.com")
    reminder = InspectionReminder("inspection-104", bounced, "2026-11-04")
    result = send_inspection_reminder(mail, reminder)
    print("reminder skipped" if result is None else f"sent {result.message_id}")


if __name__ == "__main__":
    main()
