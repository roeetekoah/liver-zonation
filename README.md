<picture>
<source media="(max-width: 520px) and (prefers-color-scheme: dark)" srcset="docs/assets/hero-mobile-dark.svg">
<source media="(max-width: 520px)" srcset="docs/assets/hero-mobile-light.svg">
<source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg">
<img src="docs/assets/hero-light.svg" width="100%" alt="LiZARD — Liver Zonation Analysis, Robustness &amp; Donor effects.">
</picture>

**A donor-aware computational reanalysis of liver zonation in chronic disease.**

[Technical report](reports/Report_complete.pdf) · [Evidence and limitations](EVIDENCE.md) · [Reproduce the analysis](REPRODUCING.md)

Does transcriptional liver zonation change with fibrosis when tissue acquisition is matched? LiZARD reanalyses single-nucleus RNA data from **47 donors**, separating **38 needle-biopsy donors** from organ-tissue endpoints. Its Python/R workflow uses raw RNA counts, repeated thinning, donor pseudobulk models and sensitivity checks.

**[Roee Tekoah](https://github.com/roeetekoah)** · Analysis and writing

## Approach

Hepatocytes express different programs near portal tracts and central veins. Gribben et al. reported loss of this zonation and acquisition of biliary identity in chronic liver disease. LiZARD revisits the single-nucleus RNA evidence; the study's imaging, protein, organoid and functional results remain outside its scope.

The purpose-built Python/R suite validates RNA-assay counts, controls expected detection depth across eight deterministic thinning draws, and treats the donor as the unit of inference. It combines pericentral/periportal detection measurements with genome-wide differential expression, gene-set tests and donor/cohort sensitivity checks. A bounded runner records input and source hashes, logs each stage and stops on failed checks.

## Findings

- **No clear progressive collapse in the selected biopsy measurements.** The F1–F4 pericentral-fraction difference is +3.45 percentage points (90% CI −13.63 to +20.54). The wide interval does not establish equivalence.
- **An exploratory CYP association.** The CYP gene set trends downward in the full biopsy cohort, but self-contained test significance weakens when F0 or one F4 donor is omitted. This is a relative RNA association; it does not establish loss of enzyme activity or detoxification capacity.
- **Endpoint comparisons remain confounded.** Tissue acquisition and disease group change together, preventing isolation of a disease-stage effect in the pooled trajectory.

<a href="docs/assets/donor_metrics.png"><img src="docs/assets/donor_metrics.png" width="100%" alt="PC-like and PP-like fractions by biopsy fibrosis stage. Each point is one donor; bars show stage medians."></a>

<sub>Selected transcriptional measurements, not spatial architecture. [Estimates, methods and limitations →](EVIDENCE.md)</sub>

## Data and analysis

[Donor and gene-set tables](results/tables/analysis/) and the [Python/R source](src/README.md) accompany the [technical report](reports/Report_complete.pdf). Render saved results without the raw download or R:

```bash
python scripts/render_saved_results.py \
  --output-root /path/to/new-empty-figures
```

[Setup and full rerun →](REPRODUCING.md) · [Data provenance →](data/README.md)

---

<sub>Data: Gribben et al., *Nature* (2024), [GSE202379](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE202379). Original project work: [CC BY 4.0](LICENSE); third-party materials retain their own terms.</sub>
