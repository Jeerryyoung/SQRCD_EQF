# SQRCD counterfactual formula-discrimination benchmark

This repository contains the public computational materials for the study *Network robustness does not imply formula discrimination in annotation-based herbal pharmacology*. The primary contribution is a counterfactual benchmark separating deletion robustness from annotation-level formula discrimination across 15 fixed-composition herbal formulae. SQRCD serves as the exhaustive 16-herb case study. The Evidence Qualification Framework (EQF) is retained as a downstream claim-control layer rather than as the primary analytical result. The manuscript is currently unpublished.

The `v13-submission-lock` branch is a journal-neutral submission-candidate snapshot. It is not an accepted publication and is not yet a formal GitHub release.

## Linked research records

- Time-stamped registration: [OSF n6gjy](https://osf.io/n6gjy/)
- Public baseline archive: [Zenodo DOI 10.5281/zenodo.22031358](https://doi.org/10.5281/zenodo.22031358)
- Public code repository: [Jeerryyoung/SQRCD_EQF](https://github.com/Jeerryyoung/SQRCD_EQF)

The three services have different roles. OSF preserves the registered analysis intent and amendments; GitHub provides version-controlled code and lightweight derived outputs; Zenodo archives immutable research snapshots cited by DOI. The V13 archive is being prepared in the Zenodo draft at record 22103254. Until that draft is published and independently downloadable, the public baseline DOI must not be described as containing the V13 submission-lock files. A final manuscript should cite a Git tag and the matching version-specific Zenodo DOI, not this moving branch alone.

## Public contents

- `config/`: locked SQRCD identity, preparation metadata and analysis protocol.
- `external_benchmark/`: harmonized formula definitions, portability scripts, tests and summary outputs.
- `scripts/`: case-study, sensitivity and evidence-state reproducibility code.
- `results/`: de-identified aggregate outputs used in the manuscript and figures.
- `figures/`: final figure images and their directly corresponding summary tables.
- `journal_neutral_release/`: compact journal-independent release package, including the readable supplementary PDF, core machine-readable outputs ZIP, de-identified paired assessor ratings CSV, and data/code manifest.
- `docs/`: data-access, archive-linkage and release instructions.
- `provenance/`: release checksums and provenance metadata.
- `results/counterfactual_v13/`: global 60-test false-discovery-rate sensitivity, cross-null exception stability and matching-balance diagnostics.
- `figures/v13/`: V13 figure files generated from the locked summaries.
- `scripts/v13/`: V13 submission-lock document, figure and quality-control builders.
- `docs/v13/`: release notes, checksums and draft Zenodo metadata.

## Deliberately excluded

The public repository does not contain manuscript drafts, authors' correspondence, raw second-rater workbooks, evaluator initials or dates, credentials, local absolute paths, or third-party database exports whose redistribution terms are unclear. GEO data are referenced by accession and should be obtained from the original repository. Licensed or externally hosted pharmacology data must be retrieved from the named source under its current terms.

De-identified agreement summaries and the disagreement taxonomy are provided because they reproduce the reported framework-reproducibility results without releasing the assessors' source workbooks.

## Reproduction scope

The cross-formula portability module can be rerun with the scripts under `external_benchmark/scripts/`, subject to source availability and current database terms. The repository also provides the frozen derived summaries used for manuscript figures. Some case-study reconstruction steps depend on source exports that cannot be redistributed; those steps are represented by source identifiers, version records, hashes and derived audit tables rather than by copied database dumps.

## Environment

Python 3.11 or later is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Citation

Use the metadata in `CITATION.cff` for this release candidate. Replace the release-candidate version with the final Git tag and matching Zenodo version DOI only after both are publicly resolvable.

## License

Repository-authored code is released under GPL-3.0-only. Original derived tables and figures are released under CC BY 4.0 as described in `LICENSE-DATA`. These licenses do not override the terms of third-party databases or source publications.
