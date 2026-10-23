# LiZARD analysis suite

The current route is a purpose-built collection of scripts, not a general-purpose zonation package. [EVIDENCE.md](../EVIDENCE.md) defines the supported claim set; [REPRODUCING.md](../REPRODUCING.md) defines the input and execution contracts.

| Stage | Current scripts | Main outputs |
|---|---|---|
| Original RNA extraction | `prep/input_path.R`, `prep/05_extract_raw_panel.R`, `prep/09_extract_full_and_union.R` | Panel/metadata, raw donor pseudobulk and donor inventory |
| Fail-closed input validation | `prep/06_sanity_raw.py` | Ten checks; nonzero exit on failure |
| Cohort/run inventory | `confound/batch_qc.py` | `batch_qc.csv` |
| Eight-draw marker metrics | `census/load_bearing.py`, shared `thinning.py` | Donor counts including weak dual; five disjoint categories per draw |
| Precision and sensitivity | `confound/equivalence_bound.py`, `confound/mde.py` | Welch 90% intervals, fixed-margin results, approximate MDEs |
| Per-gene screens | `dge/dge_genomewide.py`, `dge/plan_a_genomewide.R` | Continuous rank screen; edgeR categorical F4-vs-F1 and secondary contrasts |
| Gene-set tests | `dge/geneset_camera.R`, `dge/geneset_verify.R` | CPM/TMM CAMERA, mROAST, selected-gene removal/renormalization (not decontX) |
| Five-gene burden | `dge/geneset_verify_test4.py` | Donor eligibility/burden, stage summaries and leave-one-out sensitivity |
| Focused CYP sensitivity | `dge/geneset_sensitivity.R` | F0 exclusion, donor omissions, estimable run-adjusted model |

The fresh-output runner is `scripts/run_verified.py`. The raw-free rendering route is `scripts/render_saved_results.py`. Python group scripts import `src/config.py`, which reads the data/results root environment variables; R scripts use the same roots and run from the repository root. Input row order is part of the deterministic thinning contract.

Other scripts cover exploratory coordinate scoring, signature ladders, stress/lobe summaries, Plan B within-class models and plotting. They are not all exercised by the verified runner. The optional decontX script reruns per-gene Plan A only; it does not validate the CYP gene-set trend. [Supporting result tables](../findings/README.md) are retained for the report figures.
