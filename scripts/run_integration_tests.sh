#!/usr/bin/env bash
# scripts/run_integration_tests.sh
# Run integration tests
# Generated: 2026-02-02T03:49:01.248739Z
#
# Role
# Runs integration tests, schema_guard checks, idempotency tests using stubs.
#
# Do
# - Run pytest integration suite.
# - Ensure schema_guard is exercised.
#
# Do not
# - Do not call real eBay APIs.
#
# Steps this script must perform
# - set -euo pipefail
# - cd backend
# - pytest -q tests/integration
#
# Estimated implementation size: ~160 lines
#
# Notes
# - Run with: set -euo pipefail
# - Log actionable errors, include stable error codes
# - Never write secrets to stdout, stderr, or git tracked files
