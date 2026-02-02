#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="${ROOT_DIR}/backend"

if [[ -x "${BACKEND_DIR}/.venv/bin/python" ]]; then
  PYTHON_BIN="${BACKEND_DIR}/.venv/bin/python"
else
  PYTHON_BIN="${PYTHON_BIN:-python3}"
fi

cd "${BACKEND_DIR}"

PYTHON_VERSION="$("${PYTHON_BIN}" --version)"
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
from python.config.loader import load_config
cfg = load_config("config")
print(f"validated_required_keys={len(cfg.__dataclass_fields__)}")
print(f"intl_fee_pct={cfg.intl_fee.pct_default}")
print(f"stale_selective_minutes={cfg.snapshot.stale_selective_minutes}")
print(f"stale_global_minutes={cfg.snapshot.stale_global_minutes}")
PY

echo "[preflight] py_compile"
while IFS= read -r file; do
  "${PYTHON_BIN}" -m py_compile "${file}"
done < <(find python tests -type f -name '*.py' | sort)

echo "[preflight] packaging hygiene"
for artifact in ".venv" ".pytest_cache" "__pycache__"; do
  if find . -name "${artifact}" -print -quit | grep -q .; then
    echo "ERROR: Found ${artifact} in backend/ - must be cleaned before dist"
    exit 1
  fi
done
if find . -name "*.pyc" -print -quit | grep -q .; then
  echo "ERROR: Found .pyc files in backend/ - must be cleaned before dist"
  exit 1
fi
echo "packaging_hygiene=PASS"

echo "[preflight] pytest"
"${PYTHON_BIN}" -m pytest -q
