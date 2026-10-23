# Reproducing LiZARD

There are three distinct verification levels: inspect/render committed tables, rerun the bounded models from processed RNA inputs, or extract those inputs from the original Seurat object. A successful saved-results demonstration does not establish raw-input reproduction.

## Saved-results demonstration (no raw download or R)

Install the Python dependencies below, then run from any directory:

```bash
python scripts/render_saved_results.py --output-root /path/to/new-empty-figures
```

This renders donor PC/PP fractions, the five-gene within-PC burden, and CYP sensitivity from committed tables. It writes an input/output hash manifest and rejects nonempty output directories.

## Tested environment

- Python 3.13.13, with versions pinned in `requirements.txt`.
- R 4.4.3, edgeR 4.4.2, limma 3.62.2.
- Extraction API checks: SeuratObject 5.4.0 and Matrix 1.7-2.
- The optional decontX route requires the separate `decontX` package; it is not part of the bounded verification.

```bash
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Install edgeR and limma through BiocManager for the recorded R/Bioconductor generation. For extraction, also install SeuratObject and Matrix. `R-packages.txt` is a version record, not an installer or complete dependency lock. If R cannot discover your user library, pass `--r-library /path/to/R/user-library` to the runner. On Windows, R may otherwise omit a user library when locale/home configuration differs.

## Original input preparation

Run from the repository root. The minimum download is the public GSE202379 Seurat object (~2.9 GB compressed); atlas inputs are optional (`--with-atlas`). The download is first written to a `.partial` file, renamed after success, and gzip-checked. `readRDS` accepts the compressed file directly.

```bash
bash scripts/download_data.sh
Rscript src/prep/05_extract_raw_panel.R
Rscript src/prep/09_extract_full_and_union.R
```

Set `LIVER_ZONATION_DATA_ROOT` before extraction if the large data live outside the checkout. The scripts read `raw/GSE202379_SeuratObject_AllCells.rds.gz`, a direct uncompressed `.rds`, or the historical nested `.rds` layout. `LIVER_ZONATION_SEURAT_INPUT` can point to an existing original object while outputs go to a separate data root. They select the RNA assay explicitly, validate integer counts/library totals and metadata alignment, and export:

- `processed/paper1/raw_panel_counts.csv`
- `processed/paper1/metadata_all_cells.csv`
- `processed/paper1/pseudobulk_hep_by_donor.csv`
- `processed/paper1/donor_meta.csv`

These are the only processed inputs required by the bounded runner. Neither the old SCT matrix nor Paper 2 downloads are prerequisites. Tracked signature definitions are reused. The optional `prep/01` and `prep/00` full hepatocyte matrix route is retained for other analyses. Full object extraction needs substantially more RAM than its compressed file size; it was tested with a synthetic object in this release pass, not repeated on the real object.

## Bounded model rerun

```bash
python scripts/run_verified.py \
  --data-root /path/to/liver-zonation-data \
  --output-root /path/to/new-empty-output
```

The input and output trees must be separate, and the output must be empty. The runner checks the R environment, validates processed RNA inputs with ten fail-closed checks, inventories cohort/run, rebuilds eight-draw donor metrics, intervals and normal-approximation MDE summaries, genome-wide trend and Plan A, CAMERA/mROAST composition checks, the five-gene burden and focused CYP sensitivity checks.

Each command has a log. `run-manifest.json` records input/source hashes, Python versions, commands, exit codes, output hashes and final status, including failed runs; R session/package/settings details are logged. The real-data reruns on 11 October 2026 used the existing processed RNA inputs. All previous tables matched byte for byte, including in a fresh input directory with only the four files above. This is a bounded processed-input rerun, not a claim of a clean-machine dependency install or a new original-object extraction.

## Figures and technical report

The complete report figures require the panel/metadata for the gradient and cell-type panel, plus committed supporting tables. Run from the repository root:

```bash
python presentation/make_figures.py \
  --data-root /path/to/liver-zonation-data \
  --output-root /path/to/new-empty-assets
```

An incomplete build raises an error. Review the generated files, then copy the verified assets into `presentation/assets/`. Build `reports/Report_complete.tex` from `reports/` with pdfLaTeX twice so the contents and cross-references resolve. Figure generation and report compilation are separate from model verification. Historical decks and older report editions are preserved outside this curated release and in Git history.

## Method boundaries and determinism

Binomial thinning uses probability `1500/E_raw`, giving an expected, variable total of 1,500 UMIs; it is not exact-total rarefaction. Eight fixed draws use independent gene-specific random streams. Results are independent of Python hash order and the requested gene subset, given the same row order and inputs. Donor summaries average draws; stage summaries give donors equal weight.

The optional decontX model, old lobe/stress/marker-grid checks and saved GSEA are outside the bounded rerun. They remain explicitly labelled supporting or historical evidence. The new sensitivity checks preserve the primary gene universe and test family; they qualify the exploratory CYP interpretation without changing the primary model or its result table.

## Regression checks

From the repository root, `python -m unittest discover -s tests -v` checks gene/subset determinism and refusal to reuse nonempty output. `Rscript tests/test_extraction.R` uses a tiny synthetic Seurat object with a deliberately different SCT assay/default to verify gzip lookup, RNA selection and exports. Set `LIVER_TEST_R_LIBRARY` if R needs a user-library path and `LIVER_TEST_ROOT` for a writable fixture directory. This fixture does not establish real-data provenance.
