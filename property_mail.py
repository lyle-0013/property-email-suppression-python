"""Small Infrai email client used by the property workflow."""

from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class EmailReceipt:
    message_id: str


class PropertyMail:
    def __init__(self, api_key: str | None = None, opener: Any = urlopen) -> None:
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.opener = opener
        self.base_url = "https://api.infrai.cc"

    def _request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = None if body is None else json.dumps(body).encode("utf-8")
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        if body is not None:
            headers["Idempotency-Key"] = str(uuid.uuid4())
        request = Request(f"{self.base_url}{path}", data=payload, headers=headers, method=method)
        for attempt in range(3):
            try:
                with self.opener(request) as response:
                    status = response.status
                    envelope = json.loads(response.read().decode("utf-8"))
            except HTTPError as error:
                status = error.code
                envelope = json.loads(error.read().decode("utf-8"))
            except URLError as error:
                if attempt == 2:
                    raise RuntimeError(f"transport error: {error.reason}") from error
                time.sleep(2**attempt)
                continue
            if not envelope.get("ok"):
                raise InfraiError(envelope.get("error", {}).get("code", "REQUEST_FAILED"), envelope.get("error", {}), status)
            if status == 429 and attempt < 2:
                time.sleep(2**attempt)
                continue
            return envelope.get("data", {})
        raise RuntimeError("request retries exhausted")

    def suppression_check(self, email: str) -> bool:
        # Infrai capability: email.suppression.check
        data = self._request("GET", f"/v1/email/suppression/check/{email}")
        return bool(data.get("suppressed", data.get("is_suppressed", False)))

    def suppress(self, email: str) -> None:
        self._request("POST", "/v1/email/suppression/add", {"email": email})

    def send(self, to: str, subject: str, body: str) -> EmailReceipt:
        data = self._request("POST", "/v1/email/send", {"to": to, "subject": subject, "body": body})
        return EmailReceipt(message_id=str(data["message_id"]))
