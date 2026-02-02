from datetime import datetime, timedelta, timezone
from pathlib import Path

from python.apply.apply_gate import run_apply_gate
from python.jobs.schema_guard import EXPECTED_SCHEMA_MINIMAL


class _FakeDB:
    def __init__(self, snapshot_created_at_utc: datetime) -> None:
        self.snapshot_created_at_utc = snapshot_created_at_utc
        self.sell_stops = []

    def fetch_information_schema(self):
        return EXPECTED_SCHEMA_MINIMAL

    def get_latest_snapshot_batch(self):
        return {"created_at_utc": self.snapshot_created_at_utc}

    def record_sell_stop(self, *, variant_id, status, reason):
        self.sell_stops.append((variant_id, status, reason))


def _cfg() -> dict:
    repo_root = Path(__file__).resolve().parents[3]
    return {
        "schema": {"snapshot_path": str(repo_root / "ci" / "schema_snapshot.sql")},
        "pricing": {"min_buffer_cents": 100},
    }


def test_apply_gate_aborts_on_negative_buffer_enablement_attempt() -> None:
    now = datetime(2026, 2, 2, 12, 0, tzinfo=timezone.utc)
    db = _FakeDB(snapshot_created_at_utc=now - timedelta(minutes=30))
    proposals = [
        {
            "variant_id": 101,
            "proposed_price_cents": 1000,
            "proposed_qty": 3,
            "listing_state": {},
            "snapshot": {},
        }
    ]

    def _strict_negative(*_args, **_kwargs) -> dict:
        return {
            "ok": False,
            "status": "STRICT_REJECT_NEGATIVE_BUFFER",
            "reason": "NEGATIVE_BUFFER",
            "strict_break_even_cents": 1200,
            "strict_buffer_cents": -200,
            "components": {},
        }

    result = run_apply_gate(
        run_id="run-neg-1",
        db=db,
        cfg=_cfg(),
        proposals=proposals,
        now_utc=now,
        strict_verify_fn=_strict_negative,
    )
    assert result["aborted"] is True
    assert result["abort_reason"] == "negative-buffer enablement attempt"
