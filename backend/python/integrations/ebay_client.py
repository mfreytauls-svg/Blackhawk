"""eBay integration stubs for release-safe foundation scaffolding."""

from __future__ import annotations

from typing import Any


def _request(method: str, path: str, json_body: dict | None, headers: dict, logger: Any) -> dict:
    del method, path, json_body, headers, logger
    raise NotImplementedError(
        "ebay_client._request is intentionally stubbed; implement transport, auth, "
        "429 backoff, and structured error mapping before live apply use."
    )


def update_price_and_qty(
    *,
    ebay_listing_id: str,
    price_cents: int,
    qty: int,
    idempotency_key: str,
    logger: Any,
) -> dict:
    del ebay_listing_id, price_cents, qty, idempotency_key, logger
    raise NotImplementedError(
        "ebay_client.update_price_and_qty is intentionally stubbed; implement eBay API "
        "update flow with idempotency and retry policy."
    )


def fetch_listing_state(*, ebay_listing_id: str, logger: Any) -> dict:
    del ebay_listing_id, logger
    raise NotImplementedError(
        "ebay_client.fetch_listing_state is intentionally stubbed; implement retrieval "
        "of ad_pct/currency/category and other listing state fields."
    )
