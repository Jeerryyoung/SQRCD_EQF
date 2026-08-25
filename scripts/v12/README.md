# V12 scripts

`build_v12_final_lock.py` derives matching-balance diagnostics, the global 60-test Benjamini-Hochberg sensitivity analysis, and cross-null exception summaries from the locked null-benchmark outputs.

`regenerate_v12_figures.py` rebuilds the V12 main and supplementary figures from the locked summary tables.

The scripts do not contain machine-specific paths. Set these environment variables when the archive is unpacked outside the default layout:

- `SQRCD_EQF_V10_DIR`: directory containing the locked V10 null-benchmark inputs.
- `SQRCD_EQF_V12_DIR`: V12 archive root.
- `SQRCD_EQF_DATA_DIR`: V12 `01_data` directory.
- `SQRCD_EQF_RESULTS_DIR`: V12 `02_results` directory.
- `SQRCD_EQF_FIGURES_DIR`: V12 `03_figures` directory.

The complete input archive, seeds and checksums are deposited with the matching Zenodo version; GitHub contains lightweight derived outputs and source code.
