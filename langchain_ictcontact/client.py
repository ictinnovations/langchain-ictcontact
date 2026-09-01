"""Thin client for the ICTContact / ICTDialer REST-RPC API.

ICTContact and its hosted edition ICTDialer.com run the same framework and expose
the same RPC methods at ``{base_url}/rest/<Method>``. Requests are form-encoded and
carry the ``username`` and ``password`` on every call (verified against a live
server). Nested values (like a contact) are sent as JSON strings. Responses come
back as ``[ok, data]`` — a success flag plus the payload (or an error message).
"""

from __future__ import annotations

import json
from typing import Any, Dict, Optional

import requests


class ICTContactError(RuntimeError):
    pass


class ICTContactClient:
    """Minimal ICTContact / ICTDialer RPC client.

    Args:
        base_url: Server base URL WITHOUT the ``/rest`` suffix, e.g. ``https://contact.example.com``.
        username / password: API account credentials (sent as form fields on every call).
        verify_tls: Verify TLS certificates.
        timeout: Per-request timeout in seconds.
    """

    def __init__(
        self,
        base_url: str,
        username: str,
        password: str,
        verify_tls: bool = True,
        timeout: int = 30,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self._username = username
        self._password = password
        self.verify_tls = verify_tls
        self.timeout = timeout

    def call(self, method: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Call an RPC method and return its payload. Raises ICTContactError on failure."""
        data = {"username": self._username, "password": self._password}
        for k, v in (params or {}).items():
            data[k] = json.dumps(v) if isinstance(v, (dict, list)) else v
        resp = requests.post(
            f"{self.base_url}/rest/{method}", data=data,
            headers={"Accept": "application/json"},
            verify=self.verify_tls, timeout=self.timeout,
        )
        resp.raise_for_status()
        body = resp.json() if resp.content else None
        # framework returns [ok, payload] or [false, "message"]
        if isinstance(body, list) and body and isinstance(body[0], bool):
            if body[0]:
                return body[1] if len(body) > 1 else True
            raise ICTContactError(body[1] if len(body) > 1 else f"{method} failed")
        return body

    # ---- high level operations -------------------------------------------
    def list_campaigns(self) -> Any:
        return self.call("Campaign_List")

    def campaign_status(self, campaign_id: int) -> Any:
        return self.call("Campaign_Status", {"campaign_id": campaign_id})

    def campaign_summary(self, campaign_id: int, usr_id: Optional[int] = None) -> Any:
        p = {"campaign_id": campaign_id}
        if usr_id is not None:
            p["usr_id"] = usr_id
        return self.call("Campaign_Summary", p)

    def campaign_result(self, campaign_id: int, status: Optional[str] = None) -> Any:
        p = {"campaign_id": campaign_id}
        if status:
            p["status"] = status
        return self.call("Campaign_Result", p)

    def start_campaign(self, campaign_id: int) -> Any:
        return self.call("Campaign_Start", {"campaign_id": campaign_id})

    def stop_campaign(self, campaign_id: int) -> Any:
        return self.call("Campaign_Stop", {"campaign_id": campaign_id})

    def add_contact(self, campaign_id: int, contact: Dict[str, Any]) -> Any:
        return self.call("Campaign_Contact_Create",
                         {"campaign_id": campaign_id, "contact": contact})
