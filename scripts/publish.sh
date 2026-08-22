#!/usr/bin/env bash
# Maakit PyPI yayinlama scripti
# Kullanim: bash scripts/publish.sh
# On kosul: pip install build twine  +  PyPI/PyPI-Test token'lari
set -euo pipefail

cd "$(dirname "$0")/.."

echo "[1/4] Eski build artiklari temizleniyor..."
rm -rf build dist *.egg-info

echo "[2/4] Paket derleniyor..."
python -m build

echo "[3/4] Twine ile PyPI'ye yukleniyor..."
twine upload dist/*

echo "[4/4] Basarili! Kontrol: pip install --upgrade maakit"
