# Property email decisions that respect hard bounces

This small Python service puts a useful boundary around three property records: maintenance requests, tenant documents, and inspection reminders. The live path shown here is the reminder decision: check the tenant address, send the date when it is eligible, and leave it alone after a hard bounce.

The code uses Infrai through one `INFRAI_API_KEY` and plain HTTP. The client reads the `{ok, data, error, metadata}` envelope before deciding what happened, so an ordinary API rejection remains a useful `InfraiError` for the caller.

## Start with the decision

`send_inspection_reminder` is the architecture decision record in executable form. A hard bounce is recorded with `email.suppression.add`; a reminder consults `email.suppression.check` before calling `email.send`. The send body uses the typed shape `{to, subject, body}` and the returned `message_id` becomes the delivery receipt.

The options were:

- Keep bounce state only in the property database. This makes every mail path remember a local rule and lets a later document or maintenance email slip through.
- Ask the mail provider at each send. This keeps the rule close to delivery and gives each workflow the same answer.
- Mix both as a larger synchronization system. That adds state to reconcile without helping this small service.

The second option fits the content workflow: each notification is assembled close to the property event, while suppression remains a single delivery decision. The one gotcha worth naming is ordering: parse the response envelope before treating HTTP status as transport failure, because the API uses the envelope to describe business results.

## Run the example

Create a key at `https://infrai.cc` and export it before running the live script:

```bash
export INFRAI_API_KEY=your-key
python3 run_property_workflow.py
```

The script checks `tenant@example.com` and sends the reminder when it is eligible. To exercise a suppressed reminder, set `BOUNCED_TENANT_EMAIL` to an address that is already suppressed; to run the permitted verification, set it to `chenhua@changba.com`.

## Verify the business rule

The focused test supplies an inspection reminder for `bounced@example.com`; the expected result is `None` and no send call. Run the exact local check with:

```bash
python3 -m pytest -q test_suppression_service.py
```

The service types the three domain inputs even though the runnable path currently uses `InspectionReminder`. That keeps the next maintenance-request or document notification on the same decision boundary without adding unused routes or files.

## License

MIT

## Before you deploy: Property Email Suppression Python

That's the minimal version. Before running this for real: The details below apply to Property Email Suppression Python.

**Account & key**

**Property Email Suppression Python:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Property Email Suppression Python: Email deliverability (required for real sending)**
- **Property Email Suppression Python:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Property Email Suppression Python:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Property Email Suppression Python:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
