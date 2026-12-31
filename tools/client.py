"""A small client for the FSOME Data API v2. Errors never contain the key."""

from typing import Any

import requests

BASE_URL = "https://fsome.com/api/v2"
TIMEOUT_SECONDS = 30


class FsomeError(Exception):
    """A request that could not be answered, explained for the user."""


def without_logo(row: dict[str, Any]) -> dict[str, Any]:
    """Company logos belong to the companies, so they are not passed on."""
    return {key: value for key, value in row.items() if key != "logo_url"}


class FsomeClient:
    def __init__(self, api_key: str | None) -> None:
        self._api_key = (api_key or "").strip()
        if not self._api_key:
            raise FsomeError("Add your FSOME API key.")

    def usage(self) -> dict[str, Any]:
        return self._request("GET", "/usage")

    def search(self, table: str, filters: dict[str, Any], limit: Any, cursor: str | None) -> dict[str, Any]:
        if not filters:
            raise FsomeError("Give at least one filter.")
        body: dict[str, Any] = {"filters": filters, "limit": read_limit(limit)}
        if cursor:
            body["cursor"] = cursor
        answer = self._request("POST", f"/{table}/search", body)
        return {
            "data": [without_logo(row) for row in answer.get("data") or []],
            "has_more": bool(answer.get("has_more")),
            "next_cursor": answer.get("next_cursor"),
        }

    def enrich_contact(self, match: dict[str, str]) -> dict[str, Any]:
        answer = self._request("POST", "/contacts/enrich", {**match, "allow_empty": True})
        found = bool(answer.get("found"))
        return {"found": found, "contact": without_logo(answer) if found else None}

    def _request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        try:
            response = requests.request(
                method,
                BASE_URL + path,
                json=body,
                headers={
                    "Accept": "application/json",
                    "Authorization": f"Bearer {self._api_key}",
                    "X-FSOME-Client": "dify",
                },
                timeout=TIMEOUT_SECONDS,
            )
        except requests.RequestException as error:
            raise FsomeError("FSOME could not be reached. Try again in a minute.") from error
        try:
            answer = response.json()
        except ValueError:
            answer = None
        if not isinstance(answer, dict):
            answer = {}
        if not response.ok:
            detail = answer.get("detail") or answer.get("message") or "no details"
            raise FsomeError(f"FSOME answered {response.status_code}: {detail}")
        return answer


def read_limit(value: Any) -> int:
    if value in (None, ""):
        return 10
    try:
        limit = int(value)
    except (TypeError, ValueError):
        limit = 0
    if not 1 <= limit <= 100:
        raise FsomeError("The number of records must be from 1 to 100.")
    return limit


def text(parameters: dict[str, Any], name: str) -> str | None:
    value = parameters.get(name)
    return value.strip() or None if isinstance(value, str) else None


def words(parameters: dict[str, Any], name: str) -> list[str] | None:
    """A comma-separated text as a list."""
    value = text(parameters, name)
    items = [item.strip() for item in value.split(",") if item.strip()] if value else []
    return items or None


def number_range(parameters: dict[str, Any], low: str, high: str) -> dict[str, int] | None:
    found = {key: int(parameters[name]) for key, name in (("min", low), ("max", high)) if parameters.get(name) not in (None, "")}
    return found or None


def given(**filters: Any) -> dict[str, Any]:
    """Only the filters that have a value."""
    return {key: value for key, value in filters.items() if value is not None}
