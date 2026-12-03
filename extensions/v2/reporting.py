"""Create aggregate result tables and figures for the expanded analysis."""

import json
import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from extensions.v2.prepare import ROOT, OUT
from extensions.v2.scope import LABELS


def consolidate_outputs():
    """Publish compact aggregate tables; per-model intermediates remain reproducible."""
    csv_families = {
        "main_dynamic.csv": "dynamic_*_main.csv",
        "normalized_effects.csv": "normalized_*_*.csv",
        "category_diagnostics.csv": "category_diagnostic_*.csv",
    }
    for target, pattern in csv_families.items():
        pd.concat(
            [pd.read_csv(p) for p in sorted(OUT.glob(pattern))], ignore_index=True
        ).to_csv(OUT / target, index=False)
    row_families = {
        "selection_funnels.csv": "selection_*.json",
        "stability.csv": "stability_*.json",
        "zero_coverage.csv": "zero_coverage_*.json",
        "category_coverage.csv": "category_diagnostic_coverage_*.json",
    }
    for target, pattern in row_families.items():
        pd.DataFrame(
            [json.loads(p.read_text()) for p in sorted(OUT.glob(pattern))]
        ).to_csv(OUT / target, index=False)
    for target, pattern in {
        "main_covariances.json": "covariance_*_main.json",
        "source_audits.json": "source_audit_*.json",
    }.items():
        (OUT / target).write_text(
            json.dumps(
                {p.stem: json.loads(p.read_text()) for p in sorted(OUT.glob(pattern))},
                indent=2,
            )
            + "\n"
        )


def main():
    specs = [
        "main",
        "threshold05",
        "threshold20",
        "reference_max",
        "reference26",
        "repeated_sales",
        "horizon4",
        "placebo",
        "zero_preserving",
    ]
    missing = [
        f"{c}/{s}"
        for c in LABELS
        for s in specs
        if not (OUT / f"selection_{c}_{s}.json").exists()
    ]
    if missing:
        raise RuntimeError("Incomplete core analyses: " + ",".join(missing))
    repro = json.loads((OUT / "reproduction_checks.json").read_text())
    coverage = pd.DataFrame(
        [json.loads((OUT / f"selection_{c}_main.json").read_text()) for c in LABELS]
    )
    coverage.to_csv(OUT / "main_coverage.csv", index=False)
    eligible = coverage.loc[coverage.main_eligible, "category"].tolist()
    main = pd.concat(
        [pd.read_csv(OUT / f"effects_{c}_main.csv") for c in eligible],
        ignore_index=True,
    )
    sel = main.outcome.eq("units") & (
        main.metric.eq("S") | (main.horizon.eq(8) & main.metric.isin(["P", "C"]))
    )
    primary = main[sel].copy()
    primary["p_holm"] = multipletests(primary.p_value, method="holm")[1]
    primary.to_csv(OUT / "primary_corrected.csv", index=False)
    hh = pd.read_csv(OUT / "household_effects.csv")
    h = hh[hh.specification.isin(["quantity", "wait56"])].copy()
    h["p_holm"] = multipletests(h.p_value, method="holm")[1]
    h.to_csv(OUT / "household_primary_corrected.csv", index=False)
    alltab = pd.concat(
        [pd.read_csv(p) for p in sorted(OUT.glob("effects_*.csv"))], ignore_index=True
    )
    n = 0
    for _, z in alltab.groupby(["category", "specification", "outcome"]):
        S = z[z.metric.eq("S")].estimate.iloc[0]
        for _, r in z[z.metric.eq("C")].iterrows():
            P = z[z.metric.eq("P") & z.horizon.eq(r.horizon)].estimate.iloc[0]
            np.testing.assert_allclose(r.estimate, S + P, rtol=1e-9, atol=1e-9)
            n += 1
    alltab.to_csv(OUT / "all_extension_effects.csv", index=False)
    extras = pd.concat(
        [pd.read_csv(p) for p in sorted(OUT.glob("sensitivity_extra_*.csv"))],
        ignore_index=True,
    )
    extras.to_csv(OUT / "all_extra_sensitivities.csv", index=False)
    consolidate_outputs()
    (OUT / "completion.json").write_text(
        json.dumps(
            dict(
                core_specifications=len(LABELS) * len(specs),
                main_categories=eligible,
                cumulative_identities=n,
                primary_tests=len(primary),
                household_tests=len(h),
                recomputed_categories=len(repro["primary"]),
                optional_12week_not_run=True,
            ),
            indent=2,
        )
        + "\n"
    )
    norm = pd.concat([pd.read_csv(OUT / f"normalized_{c}_main.csv") for c in eligible])
    plt.rcParams.update(
        {"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}
    )
    fig, ax = plt.subplots(figsize=(10, 5.5))
    y = np.arange(len(eligible))
    for metric, off, color, label in [
        ("S", -0.2, "#254b73", "During sale"),
        ("P", 0, "#888888", "Following 8 weeks"),
        ("C", 0.2, "#168c86", "Cumulative through week +8"),
    ]:
        z = (
            norm[norm.metric.eq(metric) & norm.horizon.eq(0 if metric == "S" else 8)]
            .set_index("category")
            .loc[eligible]
        )
        ax.errorbar(
            z.estimate,
            y + off,
            xerr=np.vstack([z.estimate - z.ci_low, z.ci_high - z.estimate]),
            fmt="o",
            capsize=3,
            color=color,
            label=label,
        )
    ax.set_yticks(y, [LABELS[c] for c in eligible])
    ax.invert_yaxis()
    ax.axvline(0, color="black", lw=0.7)
    ax.set_xlabel(
        "Adjusted packages / pre-event weekly packages (weeks of baseline sales)"
    )
    ax.set_title("Promotion dynamics across seven daily-consumable types")
    ax.legend(fontsize=8)
    fig.text(
        0.02,
        0.01,
        "Pointwise 95% UPC-cluster intervals. Observational associations; selected complete-price windows.",
        fontsize=8,
    )
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fp = ROOT / "results/extension_v2/figures/comparison.png"
    fig.savefig(fp, dpi=170)
    plt.close(fig)
    print(
        f"Completed {len(LABELS)*len(specs)} core specifications; {n} cumulative identities verified.",
        flush=True,
    )


if __name__ == "__main__":
    main()
