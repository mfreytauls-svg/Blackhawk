#!/usr/bin/env bash
# scripts/dev_setup.sh
# Dev setup
# Generated: 2026-02-02T03:49:01.248739Z
#
# Role
# Prepares local environment, creates venv, installs deps, validates config presence.
#
# Do
# - Create backend venv.
# - Install requirements.
# - Verify config files exist.
# - Run schema_guard in check only mode if DB reachable.
#
# Do not
# - Do not create or modify production data.
# - Do not print secrets.
#
# Steps this script must perform
# - set -euo pipefail
# - create venv
# - pip install
# - basic sanity checks
#
# Estimated implementation size: ~220 lines
#
# Notes
# - Run with: set -euo pipefail
# - Log actionable errors, include stable error codes
# - Never write secrets to stdout, stderr, or git tracked files
