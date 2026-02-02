"""Pytest guards for Blackhawk safety test suite."""

from __future__ import annotations

import pytest


def pytest_collection_modifyitems(config, items) -> None:
    """Fail fast when discovery accidentally yields zero tests."""
    del config
    if not items:
        raise pytest.UsageError("No tests were collected; refusing to pass CI with zero coverage.")
