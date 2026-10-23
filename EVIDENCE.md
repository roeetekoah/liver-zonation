# LiZARD evidence map

This page links the current claims to their methods, result tables and limitations.

## Cohorts

| Analysis | Donors | Comparison and input |
|---|---:|---|
| Study inventory | 47 | 4 healthy, 38 biopsy, 5 explant; 99,809 nuclei in the saved metadata |
| Matched biopsy measurements | 38 | F0/F1/F2/F3/F4 = 2/8/12/12/4; raw RNA panel; eight deterministic 1,500-UMI thinning draws |
| F1–F4 endpoint comparison | 12 | 8 F1 versus 4 F4 biopsy donors |
| Gene-set trend | 38 | Continuous F0–F4 trend on donor pseudobulk, raw RNA counts with CPM/TMM checks |
| Within-PC detox measure | 37 eligible | At least one of eight draws with ≥20 PC-like nuclei; average usable draws (36 donors: eight; one: seven); five-gene burden |

## Claims and boundaries

| Public statement | Current evidence | Source | Boundary |
|---|---|---|---|
| No clear progressive collapse in the selected matched-biopsy transcriptional measurements | PC/PP/strict-dual/null measurements are flat or non-monotone. F1→F4 PC fraction: +0.0345, 90% CI [−0.1363, +0.2054] | [`load_bearing_donor_table.csv`](results/tables/analysis/load_bearing_donor_table.csv), [`equivalence_bound.csv`](results/tables/analysis/equivalence_bound.csv), `src/census/load_bearing.py` | Fixed ±0.05 and ±0.10 equivalence are not established. These measurements do not observe spatial architecture |
| The historical four-column display omits weak dual | Weak-dual remainder: 3,790.6 of 40,303 retained biopsy nuclei across eight draws (9.41%) | [`load_bearing_donor_table.csv`](results/tables/analysis/load_bearing_donor_table.csv), `src/census/load_bearing.py` | The five columns including weak dual form a disjoint complete partition in each draw; counts are draw averages |
| An exploratory CYP association appears in the full F0–F4 cohort | CAMERA: 13 genes, Down, FDR 2.32×10⁻⁶. mROAST: Down, FDR 0.0152 | [`geneset_camera.csv`](results/tables/analysis/geneset_camera.csv), [`geneset_verify_roast.csv`](results/tables/analysis/geneset_verify_roast.csv), `src/dge/geneset_camera.R`, `src/dge/geneset_verify.R` | mROAST FDR becomes 0.120 without F0 and 0.0615 after omitting F4 donor 12. CAMERA remains significant in all omissions. Neither test measures enzyme activity or absolute molecules |
| A related within-PC burden also declines | Five-gene measure: F1 11.861 → F4 9.015; difference −2.846, 95% CI [−4.383, −1.309], Welch p=0.0022; stage trend ρ=−0.461, p=0.0041 | [`geneset_verify_within_pc_detox.csv`](results/tables/analysis/geneset_verify_within_pc_detox.csv), `src/dge/geneset_verify_test4.py` | This five-gene measure overlaps the 13-gene CYP set in only two genes; it is corroborating, not an identical replication |
| No individual zonation marker is significant in Plan A | GLUL FDR 0.803; CYP3A4 FDR 0.851; 64 genes pass FDR overall, dominated by biliary/ductular signals | [`dge_planA_F4vsF1.csv`](results/tables/analysis/dge_planA_F4vsF1.csv), `src/dge/plan_a_genomewide.R` | Lack of per-gene significance is not proof of no coordinated program change |
| The biliary rise is an open source-attribution lead | decontX reduces the per-gene hit count and changes which biliary genes remain; the cohort also shows a ductular increase | [`dge_planA_decontx_F4vsF1.csv`](results/tables/analysis/dge_planA_decontx_F4vsF1.csv), `src/dge/decontX_replan_a.R` | decontX was applied to per-gene Plan A, not to the CYP gene-set trend. Do not claim that the detox set “survives decontX” |
| Endpoint disease and acquisition effects cannot be separated in this cohort | Healthy and end-stage groups are organ tissue; F0–F4 disease series is needle biopsy; run/source association is strong | [`batch_qc.csv`](results/tables/analysis/batch_qc.csv), `src/confound/batch_qc.py` | Cross-lineage stress is compatible with a handling effect but does not identify a single causal mechanism |

## Focused sensitivity and settings

[View the CYP sensitivity comparison](docs/assets/detox_sensitivity.png).

The primary continuous model is `~ 1 + F`, all 38 F0–F4 biopsy donors. CAMERA uses log2(CPM+1), preset `inter.gene.cor=0.01`, `use.ranks=FALSE`; this does not estimate each set's correlation. mROAST uses TMM log-CPM, mean statistic, 9,999 rotations, seed 0. Each test adjusts across the ten defined sets. The five-gene burden shares only CYP2E1/CYP1A2 with the 13-gene set and uses a changing PC gate; it is not independent biological replication.

[`geneset_CYP_sensitivity.csv`](results/tables/analysis/geneset_CYP_sensitivity.csv) preserves the original expression universe and ten-set family while testing F0 exclusion, all 38 single-donor omissions with CAMERA, the four F4 omissions with mROAST, and an estimable run-adjusted model. The run-adjusted model has rank 10/10 and 28 residual degrees of freedom (CYP CAMERA FDR 2.34×10⁻⁵; mROAST 0.0468). This does not establish immunity to batch or other confounding. Scenario p-values are descriptive, not an adjusted family across sensitivity scenarios.

[`within_pc_detox_donors.csv`](results/tables/analysis/within_pc_detox_donors.csv) exposes eligibility and donor burdens; [`within_pc_detox_sensitivity.csv`](results/tables/analysis/within_pc_detox_sensitivity.csv) gives the F0 exclusion and all 37 usable-donor omissions. Leave-one-out ρ spans −0.503 to −0.415 (p 0.0018–0.0118).

## Verification state

On 11 October 2026, the complete bounded Python/R route passed twice in fresh directories, including one containing only the four documented processed inputs and no SCT cache. All pre-existing result tables were byte-identical to the prior release and between repeats. Ten fail-closed checks validated raw-panel/metadata alignment and exact panel-to-pseudobulk agreement. New sensitivity tables qualify the CYP interpretation as exploratory.

This verifies execution from the available processed RNA inputs. The real multi-gigabyte Seurat object was not re-extracted in this pass. Extraction API/path/assay selection was tested using a synthetic Seurat object with an SCT default and known RNA counts; that fixture is not biological validation. The optional saved decontX, older budget/marker-set grids, lobe and cross-lineage summaries are scoped supporting analyses, outside the bounded rerun.
