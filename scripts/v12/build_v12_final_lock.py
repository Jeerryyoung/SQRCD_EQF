from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
import pandas as pd


REPOSITORY = Path(__file__).resolve().parents[2]
V10 = Path(os.environ.get("SQRCD_EQF_V10_DIR", REPOSITORY / "inputs" / "v10"))
V12 = Path(os.environ.get("SQRCD_EQF_V12_DIR", REPOSITORY))
DATA = Path(os.environ.get("SQRCD_EQF_DATA_DIR", V12 / "01_data"))
RESULTS = Path(os.environ.get("SQRCD_EQF_RESULTS_DIR", V12 / "02_results"))


def benjamini_hochberg(values: pd.Series) -> pd.Series:
    """Return monotone Benjamini-Hochberg adjusted values."""
    numeric = values.astype(float).to_numpy()
    order = np.argsort(numeric)
    ranked = numeric[order]
    adjusted = ranked * len(ranked) / np.arange(1, len(ranked) + 1)
    adjusted = np.minimum.accumulate(adjusted[::-1])[::-1]
    restored = np.empty_like(adjusted)
    restored[order] = np.minimum(adjusted, 1.0)
    return pd.Series(restored, index=values.index)


def degree_map(path: Path) -> dict[str, int]:
    frame = pd.read_csv(path, usecols=["canonical_herb_id", "node_id"])
    return frame.groupby("canonical_herb_id")["node_id"].nunique().astype(int).to_dict()


def pooled_smd(observed: list[float], sampled: list[float]) -> float:
    """Standardized mean difference using the pooled within-set SD."""
    observed_array = np.asarray(observed, dtype=float)
    sampled_array = np.asarray(sampled, dtype=float)
    if len(observed_array) < 2 or len(sampled_array) < 2:
        return float("nan")
    pooled_variance = (observed_array.var(ddof=1) + sampled_array.var(ddof=1)) / 2.0
    difference = sampled_array.mean() - observed_array.mean()
    if pooled_variance <= 0:
        return 0.0 if np.isclose(difference, 0.0) else math.copysign(float("inf"), difference)
    return float(difference / math.sqrt(pooled_variance))


def parse_herbs(value: str) -> list[str]:
    return [item for item in str(value).split("|") if item]


def balance_for_null(
    path: Path,
    null_name: str,
    observed_herbs: dict[str, list[str]],
    target_degree: dict[str, int],
    compound_degree: dict[str, int],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    frame = pd.read_csv(path, usecols=["formula_id", "formula_name_en", "replicate", "node_type", "herbs"])
    frame = frame[frame["node_type"].eq("target")].drop(columns="node_type")
    rows: list[dict[str, object]] = []
    for record in frame.itertuples(index=False):
        sampled = parse_herbs(record.herbs)
        observed = observed_herbs[record.formula_id]
        observed_target = [target_degree.get(herb, 0) for herb in observed]
        sampled_target = [target_degree.get(herb, 0) for herb in sampled]
        observed_compound = [compound_degree.get(herb, 0) for herb in observed]
        sampled_compound = [compound_degree.get(herb, 0) for herb in sampled]
        rows.append(
            {
                "null_name": null_name,
                "formula_id": record.formula_id,
                "formula_name_en": record.formula_name_en,
                "replicate": int(record.replicate),
                "target_degree_smd": pooled_smd(observed_target, sampled_target),
                "compound_degree_smd": pooled_smd(observed_compound, sampled_compound),
                "observed_mean_target_degree": float(np.mean(observed_target)),
                "sampled_mean_target_degree": float(np.mean(sampled_target)),
                "observed_mean_compound_degree": float(np.mean(observed_compound)),
                "sampled_mean_compound_degree": float(np.mean(sampled_compound)),
            }
        )
    replicate = pd.DataFrame(rows)
    summaries: list[dict[str, object]] = []
    for (formula_id, formula_name), group in replicate.groupby(["formula_id", "formula_name_en"], sort=True):
        row: dict[str, object] = {
            "null_name": null_name,
            "formula_id": formula_id,
            "formula_name_en": formula_name,
            "replicates": len(group),
        }
        for metric, label in [("target_degree_smd", "target"), ("compound_degree_smd", "compound")]:
            values = group[metric].replace([np.inf, -np.inf], np.nan).dropna().to_numpy(float)
            absolute = np.abs(values)
            row[f"median_abs_{label}_degree_smd"] = float(np.median(absolute))
            row[f"q025_abs_{label}_degree_smd"] = float(np.quantile(absolute, 0.025))
            row[f"q975_abs_{label}_degree_smd"] = float(np.quantile(absolute, 0.975))
            row[f"proportion_abs_{label}_degree_smd_lt_0_1"] = float(np.mean(absolute < 0.1))
        summaries.append(row)
    return replicate, pd.DataFrame(summaries)


def exception_stability() -> pd.DataFrame:
    source = pd.read_csv(RESULTS / "v10_target_fdi_all_nulls.csv")
    label_order = [
        "herb_count_only",
        "target_degree",
        "target_plus_compound_degree",
        "herb_label_permutation",
    ]
    short = {
        "herb_count_only": "count",
        "target_degree": "target_degree",
        "target_plus_compound_degree": "joint_degree",
        "herb_label_permutation": "label_permutation",
    }
    rows: list[dict[str, object]] = []
    for (formula_id, formula_name), group in source.groupby(["formula_id", "formula_name_en"], sort=True):
        indexed = group.set_index("null_name")
        result: dict[str, object] = {"formula_id": formula_id, "formula_name_en": formula_name}
        significant: list[str] = []
        outside: list[str] = []
        for null_name in label_order:
            record = indexed.loc[null_name]
            prefix = short[null_name]
            result[f"{prefix}_outside_95"] = not bool(record["within_95"])
            result[f"{prefix}_empirical_p_two_sided"] = float(record["empirical_p_two_sided"])
            result[f"{prefix}_bh_fdr"] = float(record["bh_fdr"])
            if not bool(record["within_95"]):
                outside.append(null_name)
            if float(record["bh_fdr"]) < 0.05:
                significant.append(null_name)
        if len(significant) >= 3:
            interpretation = "Cross-null annotation-level exception"
        elif significant == ["target_plus_compound_degree"]:
            interpretation = "Joint-degree annotation-level exception"
        elif significant == ["herb_label_permutation"]:
            interpretation = "Identity-permutation annotation-level exception"
        elif significant:
            interpretation = "Null-specific annotation-level exception"
        elif formula_id == "F000" and "target_plus_compound_degree" in outside:
            interpretation = "Nominal joint-null deviation; not FDR-stable"
        elif outside:
            interpretation = "Outside an empirical interval; not FDR-stable"
        else:
            interpretation = "Topology-compatible across tested nulls"
        result["fdr_significant_nulls_n"] = len(significant)
        result["outside_95_nulls_n"] = len(outside)
        result["interpretation"] = interpretation
        rows.append(result)
    return pd.DataFrame(rows)


def global_bh_sensitivity() -> pd.DataFrame:
    """Apply one conservative BH adjustment across all 60 target-FDI tests."""
    source = pd.read_csv(RESULTS / "v10_target_fdi_all_nulls.csv")
    source = source[(source["node_type"].eq("target")) & (source["metric"].eq("fdi"))].copy()
    if len(source) != 60:
        raise AssertionError(f"Expected 60 target-FDI tests, found {len(source)}")
    source["bh_fdr_global_60"] = benjamini_hochberg(source["empirical_p_two_sided"])
    source["fdr_stable_within_family"] = source["bh_fdr"] < 0.05
    source["fdr_stable_global_60"] = source["bh_fdr_global_60"] < 0.05
    columns = [
        "null_name", "formula_id", "formula_name_en", "observed",
        "empirical_p_two_sided", "bh_fdr", "bh_fdr_global_60",
        "within_95", "fdr_stable_within_family", "fdr_stable_global_60",
    ]
    return source[columns].sort_values(["bh_fdr_global_60", "empirical_p_two_sided", "null_name", "formula_id"])


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    target_degree = degree_map(DATA / "herb_target_edges.csv")
    compound_degree = degree_map(DATA / "herb_compound_edges.csv")
    real = pd.read_csv(RESULTS / "v10_real_formula_topology_metrics.csv")
    observed_herbs = {
        row.formula_id: parse_herbs(row.herbs)
        for row in real[real["node_type"].eq("target")].itertuples(index=False)
    }

    specifications = [
        (
            RESULTS / "v10_degree_matched_pseudo_formula_metrics.csv.gz",
            "target_degree",
        ),
        (
            RESULTS / "v10_dual_degree_matched_pseudo_formula_metrics.csv.gz",
            "target_plus_compound_degree",
        ),
    ]
    replicate_frames = []
    summary_frames = []
    for path, null_name in specifications:
        replicate, summary = balance_for_null(
            path,
            null_name,
            observed_herbs,
            target_degree,
            compound_degree,
        )
        replicate_frames.append(replicate)
        summary_frames.append(summary)

    replicate_output = pd.concat(replicate_frames, ignore_index=True)
    summary_output = pd.concat(summary_frames, ignore_index=True)
    replicate_output.to_csv(RESULTS / "v12_matching_balance_replicates.csv.gz", index=False, compression="gzip")
    summary_output.to_csv(RESULTS / "v12_matching_balance_summary.csv", index=False)

    exception_output = exception_stability()
    exception_output.to_csv(RESULTS / "v12_cross_null_exception_stability.csv", index=False)

    global_output = global_bh_sensitivity()
    global_output.to_csv(RESULTS / "v12_global_60_test_bh_sensitivity.csv", index=False)

    comparison = summary_output.pivot(index=["formula_id", "formula_name_en"], columns="null_name")
    target_change = (
        comparison["median_abs_target_degree_smd"]["target_plus_compound_degree"]
        - comparison["median_abs_target_degree_smd"]["target_degree"]
    )
    compound_change = (
        comparison["median_abs_compound_degree_smd"]["target_plus_compound_degree"]
        - comparison["median_abs_compound_degree_smd"]["target_degree"]
    )
    key = {
        "formulae_joint_improved_target_balance_n": int((target_change < 0).sum()),
        "formulae_joint_improved_compound_balance_n": int((compound_change < 0).sum()),
        "median_abs_target_smd_target_null": float(summary_output[summary_output.null_name.eq("target_degree")]["median_abs_target_degree_smd"].median()),
        "median_abs_target_smd_joint_null": float(summary_output[summary_output.null_name.eq("target_plus_compound_degree")]["median_abs_target_degree_smd"].median()),
        "median_abs_compound_smd_target_null": float(summary_output[summary_output.null_name.eq("target_degree")]["median_abs_compound_degree_smd"].median()),
        "median_abs_compound_smd_joint_null": float(summary_output[summary_output.null_name.eq("target_plus_compound_degree")]["median_abs_compound_degree_smd"].median()),
    }
    key["global_60_fdr_stable_tests_n"] = int(global_output["fdr_stable_global_60"].sum())
    key["global_60_fdr_stable_formulae_n"] = int(global_output.loc[global_output["fdr_stable_global_60"], "formula_id"].nunique())
    pd.Series(key, name="value").to_csv(RESULTS / "v12_diagnostic_key_results.csv", header=True)
    print(pd.Series(key).to_string())
    print(exception_output[["formula_id", "formula_name_en", "fdr_significant_nulls_n", "interpretation"]].to_string(index=False))
    print("\nGlobal 60-test BH sensitivity (q < 0.05):")
    print(global_output.loc[global_output["fdr_stable_global_60"], ["null_name", "formula_id", "empirical_p_two_sided", "bh_fdr", "bh_fdr_global_60"]].to_string(index=False))


if __name__ == "__main__":
    main()
