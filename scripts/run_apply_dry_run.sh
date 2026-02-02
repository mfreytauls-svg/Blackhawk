#!/usr/bin/env bash
# scripts/run_apply_dry_run.sh
# Apply dry run
# Generated: 2026-02-02T03:49:01.248739Z
#
# Role
# Executes apply pipeline without calling eBay, writes apply_decisions only.
#
# Do
# - Run schema_guard.
# - Compute proposals.
# - Run strict verifier.
# - Enforce sell stops.
# - Write decisions to DB.
#
# Do not
# - Do not call eBay update endpoints.
# - Do not enable qty > 0 if strict verifier would fail.
#
# Steps this script must perform
# - set -euo pipefail
# - export LMCC_APPLY_MODE=dry_run
# - run python/jobs/apply_run.py
#
# Estimated implementation size: ~180 lines
#
# Notes
# - Run with: set -euo pipefail
# - Log actionable errors, include stable error codes
# - Never write secrets to stdout, stderr, or git tracked files
