#!/usr/bin/env bash
# Minimum input for the selected route; optional historical atlas inputs via --with-atlas.
set -euo pipefail
WITH_ATLAS=false
if [[ "${1:-}" == "--with-atlas" ]]; then WITH_ATLAS=true
elif [[ $# -gt 0 ]]; then echo "Usage: bash scripts/download_data.sh [--with-atlas]" >&2; exit 2; fi
DATA_ROOT="${LIVER_ZONATION_DATA_ROOT:-data}"
mkdir -p "$DATA_ROOT/raw"
cd "$DATA_ROOT/raw"
dl () {
  if [[ -s "$2" ]]; then echo "== have $2 (skip)"; return; fi
  curl -L --fail --retry 3 -o "$2.partial" "$1"
  mv "$2.partial" "$2"
}
dl "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE202nnn/GSE202379/suppl/GSE202379_SeuratObject_AllCells.rds.gz" \
   "GSE202379_SeuratObject_AllCells.rds.gz"
gzip -t GSE202379_SeuratObject_AllCells.rds.gz
if $WITH_ATLAS; then
  dl "https://zenodo.org/records/17735587/files/combined_scRNAseq_atlas_M5M6M7M8.mat?download=1" "combined_scRNAseq_atlas_M5M6M7M8.mat"
  dl "https://zenodo.org/records/17735587/files/zon_struct_all_full.mat?download=1" "zon_struct_all_full.mat"
  dl "https://github.com/OranYak/Human-liver/archive/refs/heads/main.zip" "Human-liver-main.zip"
  echo "Optional atlas supplementary tables and code extraction: see data/data_urls.md."
fi
echo "Input ready. From the repository root, run prep/05, prep/09, then scripts/run_verified.py."
