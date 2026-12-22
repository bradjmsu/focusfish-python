"""Zero-dependency Python client for the FocusFish public REST API."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Optional


DEFAULT_BASE_URL = "https://api.focusfish.ai"


class FocusFishError(RuntimeError):
    """Raised when the FocusFish API returns a non-2xx response."""

    def __init__(self, status_code: int, message: str, payload: Any = None) -> None:
        super().__init__(f"FocusFish API error {status_code}: {message}")
        self.status_code = status_code
        self.message = message
        self.payload = payload


class FocusFishClient:
    """Thin client for the FocusFish REST API (https://docs.focusfish.ai)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
    ) -> None:
        self.api_key = api_key or os.environ.get("FOCUSFISH_API_KEY", "")
        if not self.api_key:
            raise ValueError("api_key is required (or set FOCUSFISH_API_KEY)")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        headers = {
            "X-API-Key": self.api_key,
            "Accept": "application/json",
            "User-Agent": "focusfish-python/0.1.0",
        }
        data: Optional[bytes] = None
        if body is not None:
            cleaned = {k: v for k, v in body.items() if v is not None}
            data = json.dumps(cleaned).encode("utf-8")
            headers["Content-Type"] = "application/json"

        req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw)
                detail = payload.get("detail") or payload.get("message") or raw
            except ValueError:
                payload = raw
                detail = raw or exc.reason
            raise FocusFishError(exc.code, str(detail), payload=payload) from exc

    # Account & Jobs
    def whoami(self) -> Any:
        return self.request("GET", "/api/v1/account/whoami")

    def get_job(self, job_id: str) -> Any:
        safe_id = urllib.parse.quote(job_id, safe="")
        return self.request("GET", f"/api/v1/jobs/{safe_id}")

    # Company
    def company_profile(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/company/profile", params)

    def company_resolve(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/company/resolve", params)

    def company_stack(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/company/stack", params)

    def company_hiring(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/company/hiring", params)

    def company_news(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/company/news", params)

    def company_footprint(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/company/footprint", params)

    # Evaluate
    def evaluate_classify(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/evaluate/classify", params)

    def evaluate_score(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/evaluate/score", params)

    def evaluate_check(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/evaluate/check", params)

    def evaluate_extract(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/evaluate/extract", params)

    def evaluate_deep_check(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/evaluate/deep-check", params)

    def evaluate_deep_extract(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/evaluate/deep-extract", params)

    def evaluate_company(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/evaluate/company", params)

    def evaluate_person(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/evaluate/person", params)

    # Briefs
    def brief_company(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/brief/company", params)

    def brief_company_summary(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/brief/company-summary", params)

    def brief_person(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/brief/person", params)

    def brief_person_summary(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/brief/person-summary", params)

    # Person
    def person_profile(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/person/profile", params)

    def person_movement(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/person/movement", params)

    def person_mentions(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/person/mentions", params)

    def person_playbook(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/person/playbook", params)

    # Contact Verification
    def email_find(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/email/find", params)

    def email_from_linkedin(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/email/from-linkedin", params)

    def email_unmask(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/email/unmask", params)

    def email_verify(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/email/verify", params)

    def phone_find(self, **params: Any) -> Any:
        return self.request("POST", "/api/v1/phone/find", params)
