"""Acquire, audit, estimate, and plot the independently analyzed data sources."""

from pathlib import Path
import argparse
from src.data_acquisition import acquire
from src.data_validation import audit
from src.promotion_detection import audit_events
from src.visualization import figures
from src.store_panel import build_store_panel
from src.event_study import run_store_effects
from src.household_analysis import household_analysis
from src.robustness import robustness
from src.category_check import category_check
from src.report_figures import report_figures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download missing pinned, checksum-verified inputs",
    )
    parser.add_argument(
        "--robustness",
        action="store_true",
        help="Recompute all sensitivity and placebo analyses",
    )
    parser.add_argument(
        "--audit-only",
        action="store_true",
        help="Run the original household-source feasibility audit only",
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    acquire(root, download=args.download)
    audit(root)
    decision = audit_events(root)
    figures(root)
    if args.audit_only:
        print("Household-only RQ1 decision:", decision["status"])
        return
    print(
        "Household-only RQ1 is not estimated. Proceeding with the separately specified store-data design."
    )
    for category in ["lnd", "tti"]:
        build_store_panel(root, category)
        if run_store_effects(root, category) is None:
            raise RuntimeError(f"Insufficient store-level support for {category}")
    household_analysis(root)
    category_check(root)
    if args.robustness:
        robustness(root)
    report_figures(root)
    print(
        "Completed. Review aggregate results and methodological limits before interpretation."
    )


if __name__ == "__main__":
    main()
