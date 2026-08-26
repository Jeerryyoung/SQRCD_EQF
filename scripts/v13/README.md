# V13 build scripts

These scripts reproduce the locked V13 figures and submission-package quality-control outputs from the project analysis tree. They do not download or redistribute third-party database exports.

Set `SQRCD_ANALYSIS_ROOT` to the directory containing `生信V9` and `生信V13` before running the manuscript builders. `SQRCD_PROJECT_ROOT` may be used instead when the standard project directory name is retained. Set `LIBREOFFICE_PATH` if `soffice` is not on `PATH`, and set `SQRCD_V13_QA_ROOT` when rebuilding contact sheets outside the repository.

The public repository also includes frozen summary outputs and released figures so that the reported numerical results can be audited without rebuilding the DOCX files.
