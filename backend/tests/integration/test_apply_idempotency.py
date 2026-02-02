from datetime import datetime, timedelta, timezone
from pathlib import Path

from python.apply.apply_gate import run_apply_gate
from python.apply.strict_verifier import StrictDecision
from python.jobs.schema_guard import EXPECTED_SCHEMA_MINIMAL


class _FakeDB:
    def __init__(self, now: datetime) -> None:
        self.now = now
        self.apply_logs: set[tuple[str, int]] = set()
        self.decisions = []

    def fetch_information_schema(self):
        return EXPECTED_SCHEMA_MINIMAL

    def get_latest_snapshot_batch(self):
        return {"created_at_utc": self.now - timedelta(minutes=10)}

    def has_apply_log(self, *, run_id: str, variant_id: int) -> bool:
        return (run_id, variant_id) in self.apply_logs

    def record_apply_decision(self, *, run_id: str, variant_id: int, proposal, strict_decision, status):
        self.apply_logs.add((run_id, variant_id))
        self.decisions.append((run_id, variant_id, status, strict_decision.buffer_cents))

    def record_sell_stop(self, *, variant_id, status, reason):
        self.decisions.append(("sell_stop", variant_id, status, reason))


class _FakeEbayClient:
    def __init__(self) -> None:
        self.calls = []

    def update_price_and_qty(self, **kwargs):
        self.calls.append(kwargs)
        return {"ok": True}


def _cfg() -> dict:
    repo_root = Path(__file__).resolve().parents[3]
    return {
        "schema": {"snapshot_path": str(repo_root / "ci" / "schema_snapshot.sql")},
        "pricing": {"min_buffer_cents": 100},
    }


def test_apply_gate_is_idempotent_for_same_run_id() -> None:
    now = datetime(2026, 2, 2, 12, 0, tzinfo=timezone.utc)
    db = _FakeDB(now)
    ebay_client = _FakeEbayClient()
    proposal = {
        "variant_id": 99,
        "ebay_listing_id": "EBAY-99",
        "proposed_price_cents": 5000,
        "proposed_qty": 2,
        "listing_state": {},
        "snapshot": {},
    }

    def _strict_pass(*_args, **_kwargs):
        return StrictDecision(
            strict_break_even_cents=4700,
            buffer_cents=300,
            decision_status="PASS",
            decision_reason="PASS",
            components={},
            calc_at_utc=now,
        )

    run_apply_gate(
        run_id="run-idem-1",
        db=db,
        cfg=_cfg(),
        proposals=[proposal],
        now_utc=now,
        strict_verify_fn=_strict_pass,
        ebay_client=ebay_client,
    )
    run_apply_gate(
        run_id="run-idem-1",
        db=db,
        cfg=_cfg(),
        proposals=[proposal],
        now_utc=now,
        strict_verify_fn=_strict_pass,
        ebay_client=ebay_client,
    )

    assert len(ebay_client.calls) == 1
    assert len([d for d in db.decisions if d[2] == "OK_APPLIED"]) == 1
