"""Publication figures generated exclusively from computed aggregate results."""

import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

COLORS = {"lnd": "#126b77", "tti": "#ba7040"}
TITLES = {"lnd": "Laundry detergent", "tti": "Bathroom tissue"}


def save(fig, path):
    fig.savefig(path, dpi=190, bbox_inches="tight")
    plt.close(fig)


def report_figures(root):
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titleweight": "bold",
            "axes.labelcolor": "#24364b",
            "text.color": "#24364b",
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )
    out = root / "results/figures"
    out.mkdir(parents=True, exist_ok=True)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.5))
    for category, ax in zip(["lnd", "tti"], axs):
        d = pd.read_csv(root / f"results/tables/effects_{category}_main.csv")
        d = d[(d.outcome == "units") & d.metric.isin(["S", "C"])].sort_values("horizon")
        ax.axhline(0, color="#98a5b5", lw=1)
        ax.errorbar(
            d.horizon,
            d.estimate,
            yerr=[d.estimate - d.ci_low, d.ci_high - d.estimate],
            fmt="o-",
            color=COLORS[category],
            lw=2,
            capsize=5,
        )
        ax.set(
            title=TITLES[category],
            xticks=[0, 2, 4, 8],
            xticklabels=["Sale end", "+2 weeks", "+4 weeks", "+8 weeks"],
            ylabel="Cumulative adjusted difference (packages / event)",
        )
        ax.grid(axis="y", alpha=0.13)
    fig.suptitle("Does the initial sales increase persist?", fontsize=17, y=1.03)
    fig.text(
        0.5,
        -0.055,
        "Same-UPC matched stores; baseline adjusted | 95% product-cluster intervals | Observational, selected events",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout()
    save(fig, out / "cumulative_effects.png")
    fig, axs = plt.subplots(2, 1, figsize=(10, 7.4))
    for category, ax in zip(["lnd", "tti"], axs):
        d = pd.read_csv(root / f"results/tables/dynamic_{category}_main.csv")
        d = d[d.outcome == "units"].copy()
        d["x"] = d.term.map(lambda s: 0 if s.endswith("_S") else int(s.split("_")[1]))
        d = d.sort_values("x")
        ax.axhline(0, color="#98a5b5", lw=1)
        ax.axvspan(-0.4, 0.4, color=COLORS[category], alpha=0.10)
        ax.errorbar(
            d.x,
            d.estimate,
            yerr=[d.estimate - d.ci_low, d.ci_high - d.estimate],
            fmt="o",
            color=COLORS[category],
            capsize=4,
        )
        ax.set(
            title=TITLES[category],
            xticks=list(range(-4, 9)),
            xticklabels=[
                "-4",
                "-3",
                "-2",
                "-1",
                "Sale\ntotal",
                "1",
                "2",
                "3",
                "4",
                "5",
                "6",
                "7",
                "8",
            ],
            ylabel="Adjusted package difference",
        )
        ax.grid(axis="y", alpha=0.13)
    axs[-1].set_xlabel(
        "Pre-sale weeks from start | Sale total | Post-sale weeks from end"
    )
    fig.suptitle("A post-sale decline is not universal", fontsize=17, y=1.01)
    fig.text(
        0.5,
        -0.02,
        "Sale total combines 1–4 weeks. Pre-period differences are centered on four pre-weeks; they sum to zero.",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout()
    save(fig, out / "dynamic_effects.png")
    h = pd.read_csv(root / "results/tables/household_associations.csv")
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 4.1))
    for ax, spec, title, xlabel in zip(
        axs,
        ["same_household_product_quantity", "category_wait_56_total"],
        ["Quantity per purchased product", "Days until next category purchase"],
        [
            "Adjusted difference in packages",
            "Adjusted difference in restricted waiting days",
        ],
    ):
        ax.axvline(0, color="#98a5b5", lw=1)
        for j, category in enumerate(["lnd", "tti"]):
            r = h[(h.category == category) & (h.specification == spec)].iloc[0]
            ax.errorbar(
                r.estimate,
                j,
                xerr=[[r.estimate - r.ci_low], [r.ci_high - r.estimate]],
                fmt="o",
                color=COLORS[category],
                capsize=5,
            )
        ax.set(
            yticks=[0, 1],
            yticklabels=[TITLES[k] for k in ["lnd", "tti"]],
            ylim=(-0.7, 1.7),
            xlabel=xlabel,
            title=title,
        )
    fig.suptitle("Household evidence is mixed", fontsize=17, y=1.07)
    fig.text(
        0.5,
        -0.07,
        "Separate completejourney sample | Household-cluster 95% intervals | Waiting time capped at 56 days; late starts excluded",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout()
    save(fig, out / "household_evidence.png")
    curves = pd.read_csv(root / "results/tables/household_wait_curves.csv")
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for category, ax in zip(["lnd", "tti"], axs):
        for sale, style, label in [
            (0, "--", "Below 10% discount"),
            (1, "-", "At least 10% discount"),
        ]:
            d = curves[(curves.category == category) & (curves.sale == sale)]
            ax.step(
                d.day,
                d.share_without_next_purchase,
                where="post",
                ls=style,
                label=label,
                color=COLORS[category],
                lw=2,
            )
        ax.set(
            title=TITLES[category],
            xlabel="Days after category purchase",
            xlim=(0, 55),
            ylim=(0, 1),
        )
        ax.legend(frameon=False, fontsize=9)
    axs[0].set_ylabel("Share without another recorded category purchase")
    fig.suptitle("Unadjusted purchase timing", fontsize=16, y=1.04)
    fig.text(
        0.5,
        -0.04,
        "Purchaser-conditional description, not a causal effect. All index purchases have 56 days of administrative follow-up.",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout()
    save(fig, out / "purchase_timing.png")
    if (root / "results/tables/all_effects.csv").exists():
        all_effects = pd.read_csv(root / "results/tables/all_effects.csv")
        selected = all_effects[
            (all_effects.category == "lnd")
            & (all_effects.outcome == "units")
            & (all_effects.metric == "C")
            & (all_effects.horizon == 8)
        ]
        fig, axes = plt.subplots(1, 2, figsize=(13, 6), sharey=True)
        labels = {
            "main": "Main: 10%, 13-week p90",
            "threshold_05": "5% threshold",
            "threshold_20": "20% threshold",
            "reference_max": "13-week maximum reference",
            "reference26": "26-week p90 reference",
            "no_coupon_tag": "No explicit coupon tag",
            "prevolume99": "Exclude top 1% pre-volume",
            "prevolume5": "Pre-volume at least 5/week",
            "repeated_sales": "Repeated-sale windows (different target)",
            "placebo": "Pseudo-events: no sale",
        }
        selected = selected[selected.specification.isin(labels)].sort_values(
            "specification"
        )
        for ax, metric, title in zip(
            axes, ["P", "C"], ["After-sale change: P(8)", "Sale + follow-up: C(8)"]
        ):
            plotted = all_effects[
                (all_effects.category == "lnd")
                & (all_effects.outcome == "units")
                & (all_effects.metric == metric)
                & (all_effects.horizon == 8)
                & all_effects.specification.isin(labels)
            ].sort_values("specification")
            yy = np.arange(len(plotted))
            ax.axvline(0, color="#98a5b5", lw=1)
            ax.errorbar(
                plotted.estimate,
                yy,
                xerr=[
                    plotted.estimate - plotted.ci_low,
                    plotted.ci_high - plotted.estimate,
                ],
                fmt="o",
                color=COLORS["lnd"],
                capsize=4,
            )
            ax.set(
                yticks=yy,
                yticklabels=plotted.specification.map(labels),
                xlabel="Adjusted package difference / event",
                title=title,
            )
        fig.suptitle(
            "Laundry detergent: the post-sale decline is sensitive to definition",
            fontsize=15,
            y=1.02,
        )
        fig.text(
            0.5,
            -0.01,
            "95% product-cluster intervals; samples vary across definitions. All checks are reported.",
            ha="center",
            fontsize=9,
        )
        fig.tight_layout()
        save(fig, out / "robustness.png")
