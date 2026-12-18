from __future__ import annotations

from dataclasses import dataclass

from property_mail import EmailReceipt, PropertyMail


@dataclass(frozen=True)
class MaintenanceRequest:
    request_id: str
    tenant_email: str
    summary: str


@dataclass(frozen=True)
class TenantDocument:
    document_id: str
    tenant_email: str
    name: str


@dataclass(frozen=True)
class InspectionReminder:
    inspection_id: str
    tenant_email: str
    date: str


def record_hard_bounce(mail: PropertyMail, email: str) -> str:
    mail.suppress(email)
    return f"suppressed {email}"


def send_inspection_reminder(mail: PropertyMail, reminder: InspectionReminder) -> EmailReceipt | None:
    if mail.suppression_check(reminder.tenant_email):
        return None
    return mail.send(
        reminder.tenant_email,
        f"Inspection reminder for {reminder.date}",
        f"Your property inspection is scheduled for {reminder.date}.",
    )

