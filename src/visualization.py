"""Aggregate feasibility figures, not estimated promotion effects."""

import json
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

LABELS = {
    "LAUNDRY DETERGENTS": "Laundry detergent",
    "BATH TISSUES": "Bathroom tissue",
    "HAIR CARE PRODUCTS": "Hair care",
    "VEGETABLES - SHELF STABLE": "Shelf-stable vegetables",
    "DRY NOODLES/PASTA": "Dry pasta/noodles",
    "COLD CEREAL": "Cold cereal",
    "FLUID MILK PRODUCTS": "Milk products",
    "BEEF": "Beef",
    "CHICKEN": "Chicken",
    "APPLES": "Apples",
    "SALAD MIX": "Salad mix",
}


def figures(root):
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.labelcolor": "#24364b",
            "text.color": "#24364b",
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )
    out = root / "results/figures"
    out.mkdir(parents=True, exist_ok=True)
    coverage = pd.read_csv(root / "results/tables/price_coverage.csv").sort_values(
        "max_observed_weeks"
    )
    fig, ax = plt.subplots(figsize=(9, 6.5))
    labels = coverage.product_category.map(LABELS)
    ax.barh(
        labels,
        coverage.max_observed_weeks,
        color="#cad7e2",
        label="Best-observed store-product pair",
    )
    ax.barh(
        labels,
        coverage.median_observed_weeks,
        color="#126b77",
        label="Median store-product pair",
    )
    ax.set(
        xlim=(0, 55),
        xlabel="Weeks with at least one valid purchase (out of 53)",
        title="Many transactions do not imply continuous price observation",
    )
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    fig.text(
        0.13,
        0.015,
        "Source: completejourney 1.1.1 | 11 candidate categories | Purchase-derived prices only",
        fontsize=9,
        color="#637385",
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(out / "price_coverage.png", dpi=180)
    plt.close(fig)
    e = pd.read_csv(root / "results/tables/event_feasibility.csv")
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for m, col in [(1, "#d58b45"), (2, "#126b77"), (3, "#8896a6")]:
        v = (
            e[(e.min_households == m) & (e.discount_threshold == 0.1)]
            .groupby("post_weeks")
            .isolated_runs.sum()
        )
        ax.plot(
            v.index,
            v.values,
            "o-",
            color=col,
            label=f"At least {m} household(s) per price cell",
        )
        for x, y in v.items():
            ax.annotate(
                str(y),
                (x, y),
                xytext=(3, 5),
                textcoords="offset points",
                fontsize=9,
                color=col,
            )
    ax.set(
        xticks=[2, 4, 8],
        ylim=(-3, 102),
        xlabel="Weeks after sale end",
        ylabel="Candidate events",
        title="Longer follow-up leaves too few observable sale episodes",
    )
    ax.legend(frameon=False, fontsize=9)
    fig.text(
        0.13,
        0.015,
        "10% discount threshold | 4 pre-sale weeks | No other observed sale in the window",
        fontsize=9,
        color="#637385",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(out / "event_feasibility.png", dpi=180)
    plt.close(fig)
