# Signature provenance and roles

Gene symbols are one per line. These definitions serve different analysis routes; `config.DEFAULT_SET="full"` is a historical coordinate-scoring default, not the current small-marker census definition.

| Files | Provenance | Role |
|---|---|---|
| `*_paper2_landmark.txt` (20 PC / 20 PP) | Yakubovsky et al. [Human-liver](https://github.com/OranYak/Human-liver), `Hepatocyte-{PC,PP}-LM.csv` | External-reference gene sets for current gene-set tests |
| `*_full.txt` (1,273 PC / 364 PP) | Derived by `src/prep/03_build_signatures.py` from the reference supplementary hepatocyte table and genes present in the disease cohort | Historical broad coordinate and marker-ladder checks |
| `*_expanded.txt`, `*_core.txt`, `periportal_sensitivity.txt` | Project curation / combinations of source landmarks and biology-informed anchors | Supporting marker sensitivity routes |
| `plasticity.txt` | Defined biliary/ductular marker panel | Distinct identity question, not zonation position |
| `candidates/`, `_*.txt` | Saved selection candidates, unions and hit lists | Exploratory or extraction support; not alternate current headline definitions |

The current census uses PC markers GLUL/CYP3A4 and PP markers ASS1/PCK1/HAL/ALDOB, explicitly defined in `src/census/load_bearing.py`. The 13-gene CYP and other test sets are defined in `src/dge/geneset_camera.R` and `geneset_verify.R`; the five-gene burden is separately defined in `geneset_verify_test4.py`. See [EVIDENCE.md](../../EVIDENCE.md) for their overlap, settings and limits.

Reference-derived lists retain source attribution and terms; the repository license does not relicense external data or reference definitions. Broad signature reconstruction needs optional publisher inputs; it is not part of the bounded model rerun.
