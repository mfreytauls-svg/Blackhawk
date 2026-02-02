from datetime import datetime, timedelta, timezone

from python.apply.apply_gate import _enforce_staleness_and_sell_stop
from python.apply.status_codes import DecisionStatus


class _FakeDB:
    def __init__(self) -> None:
        self.sell_stops: list[tuple[int, str, str]] = []

    def record_sell_stop(self, *, variant_id: int, status: str, reason: str) -> None:
        self.sell_stops.append((variant_id, status, reason))


def test_global_sell_stop_triggers_when_snapshot_older_than_6h() -> None:
    now = datetime(2026, 2, 2, 12, 0, tzinfo=timezone.utc)
    latest_snapshot_batch = {"created_at_utc": now - timedelta(minutes=361)}
    proposals = [{"variant_id": 1}, {"variant_id": 2}]
    db = _FakeDB()

    result = _enforce_staleness_and_sell_stop(
        db=db,
        cfg={"pricing": {"min_buffer_cents": 100}},
        latest_snapshot_batch=latest_snapshot_batch,
        proposals=proposals,
        now_utc=now,
    )
    assert result["global_sell_stop"] is True
    assert len(db.sell_stops) == 2
    assert all(stop[1] == DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value for stop in db.sell_stops)


def test_selective_sell_stop_triggers_when_snapshot_older_than_2h() -> None:
    now = datetime(2026, 2, 2, 12, 0, tzinfo=timezone.utc)
    latest_snapshot_batch = {"created_at_utc": now - timedelta(minutes=121)}
    proposals = [
        {
            "variant_id": 1,
            "variant_state": {"current_price_cents": 1000, "last_known_strict_break_even_cents": 950},
        },
        {
            "variant_id": 2,
            "variant_state": {"current_price_cents": 1400, "last_known_strict_break_even_cents": 1000},
        },
    ]
    db = _FakeDB()

    result = _enforce_staleness_and_sell_stop(
        db=db,
        cfg={"pricing": {"min_buffer_cents": 100}},
        latest_snapshot_batch=latest_snapshot_batch,
        proposals=proposals,
        now_utc=now,
    )
    assert result["global_sell_stop"] is False
    assert result["selective_sell_stop_variant_ids"] == [1]
    assert db.sell_stops == [
        (
            1,
            DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value,
            "snapshot_age_minutes_gt_120_thin_buffer",
        )
    ]
