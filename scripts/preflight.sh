#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="${ROOT_DIR}/backend"

if [[ -x "${BACKEND_DIR}/.venv/bin/python" ]]; then
  PYTHON_BIN="${BACKEND_DIR}/.venv/bin/python"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="$(command -v python)"
else
  PYTHON_BIN="$(command -v python3)"
fi

cd "${BACKEND_DIR}"

PYTHON_VERSION="$("${PYTHON_BIN}" --version)"
echo "[preflight] python_bin=${PYTHON_BIN}"
echo "[preflight] python: ${PYTHON_VERSION}"

echo "[preflight] yaml validation"
"${PYTHON_BIN}" - <<'PY'
from pathlib import Path
import yaml

cfg_dir = Path("config")
for path in sorted(cfg_dir.glob("*.yaml")):
    with path.open("r", encoding="utf-8") as fh:
        yaml.safe_load(fh)
print(f"validated_yaml_files={len(list(cfg_dir.glob('*.yaml')))}")
PY

echo "[preflight] config validation gate"
"${PYTHON_BIN}" - <<'PY'
from pathlib import Path
from python.config.loader import validate_only

print(validate_only(Path("config")))
PY

echo "[preflight] py_compile"
while IFS= read -r file; do
  "${PYTHON_BIN}" -m py_compile "${file}"
done < <(find python tests -type f -name '*.py' | sort)

echo "[preflight] pytest_collect"
"${PYTHON_BIN}" - <<'PY'
import re
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-m", "pytest", "--collect-only"],
    capture_output=True,
    text=True,
)
if result.returncode != 0:
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    raise SystemExit(result.returncode)

output = f"{result.stdout}{result.stderr}"
match = re.search(r"collected (\d+) items", output)
if not match:
    print(output)
    raise SystemExit("FAILED: unable to determine collected test count")

count = int(match.group(1))
print(f"collected_tests={count}")
if count == 0:
    raise SystemExit("FAILED: collected 0 tests")
PY

echo "[preflight] pytest"
"${PYTHON_BIN}" -m pytest -q
