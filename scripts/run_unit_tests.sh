#!/usr/bin/env bash
# scripts/run_unit_tests.sh
# Run unit tests
# Generated: 2026-02-02T03:49:01.248739Z
#
# Role
# Runs backend unit tests only, fast feedback.
#
# Do
# - Run pytest unit suite.
# - Fail nonzero on any failure.
#
# Do not
# - Do not run live integrations.
#
# Steps this script must perform
# - set -euo pipefail
# - cd backend
# - pytest -q tests/unit
#
# Estimated implementation size: ~120 lines
#
# Notes
# - Run with: set -euo pipefail
# - Log actionable errors, include stable error codes
# - Never write secrets to stdout, stderr, or git tracked files
