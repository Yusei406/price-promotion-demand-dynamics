"""Metadata-only product definitions frozen before extension effect estimation."""

import re
import pandas as pd

LABELS = {
    "lnd": "Laundry detergent",
    "tti": "Toilet paper",
    "did": "Dish detergent",
    "fsf": "Fabric softener",
    "ptw": "Paper towels",
    "sha": "Shampoo",
    "tpa": "Toothpaste",
    "bar": "Bar soap",
    "body": "Body wash",
}
SOURCE = {k: ("soa" if k in ["bar", "body"] else k) for k in LABELS}


def classify(source, metadata):
    d = metadata.copy()
    s = d.DESCRIP.fillna("").str.upper().str.strip()
    cc = pd.to_numeric(d.COM_CODE)
    keep = pd.Series(True, index=d.index)
    reason = pd.Series("included", index=d.index)
    if source == "lnd":
        keep = cc.isin([665, 666])
    elif source == "tti":
        keep = ~s.str.contains(r"MOIST|WIP", regex=True)
    elif source == "did":
        keep = ~s.str.contains(
            r"JET\s*DRY|RINSE|SNO\s*BOL|LIQUID CALGON|LEMONIZER", regex=True
        )
    elif source == "fsf":
        # Commodity 657 also contains stain removers, starch and dispensers.
        explicit = s.str.contains(
            r"SNUG|FINAL TOUCH|DOWNY|SUNRINSE|FAB.*SOFT|FAB.*SFTN|DOM.*FAB|GENERIC PINK FAB|CLING FREE|NICE N FLUFFY",
            regex=True,
        )
        keep = (cc.eq(656) | explicit) & ~s.str.contains(
            r"DISPENS|SHIPPER|ANTI.STAT|SCOTCH", regex=True
        )
    elif source == "sha":
        # Conservative name-confirmed shampoo subset; ambiguous abbreviated names excluded.
        explicit = s.str.contains(
            r"SHAM|SHMP|SHMPO|\bSH(?:A|M|P)?\b|\bSHP\b|SH/|SH\+|SH&C|2.IN.1|2IN1",
            regex=True,
        )
        keep = (
            cc.eq(961)
            & explicit
            & ~s.str.contains(
                r"ROGAINE|REGROWTH|LICE|\bRID\b|\bNIX\b|DISPL|PALLET|MAG SPEC",
                regex=True,
            )
        )
    elif source == "soa":
        bar = cc.eq(658) & ~s.str.contains(r"FELS|NAPTHA|SHIPPER", regex=True)
        body = (
            cc.eq(659)
            & s.str.contains(
                r"BODY\s*(?:WASH|SHAM)|BODYWASH|BDY\s*(?:WASH|WSH)|\bMBW\b|SHOWER GEL|DOVE BEAUTY WASH",
                regex=True,
            )
            & ~s.str.contains("SHIPPER")
        )
        d["category"] = ""
        d.loc[bar, "category"] = "bar"
        d.loc[body, "category"] = "body"
        d["included"] = bar | body
        d["reason"] = d.included.map(
            {True: "explicit_product_scope", False: "outside_or_ambiguous_scope"}
        )
        return d
    d["category"] = source
    d["included"] = keep
    d["reason"] = keep.map(
        {True: "explicit_product_scope", False: "outside_or_ambiguous_scope"}
    )
    return d


HOUSEHOLD = {
    "lnd": (
        "LAUNDRY DETERGENTS",
        ["LIQUID LAUNDRY DETERGENTS", "POWDER LAUNDRY DETERGENT"],
    ),
    "tti": ("BATH TISSUES", ["TOILET TISSUE"]),
    "did": (
        "DISHWASH DETERGENTS",
        [
            "LIQUID DISH DETERGENT",
            "AUTO DISH DETERGENT - GEL",
            "AUTO DISH DETERGENT - MONODOSE",
            "AUTOMATIC DISHWASHER DETERGENT",
        ],
    ),
    "fsf": ("LAUNDRY ADDITIVES", ["FABRIC SOFTENER LIQUID", "FABRIC SOFTENER SHEETS"]),
    "ptw": ("PAPER TOWELS", ["PAPER TOWELS & HOLDERS"]),
    "sha": ("HAIR CARE PRODUCTS", ["SHAMPOO", "DANDRUFF-MEDICATED SHAMPOOS"]),
    "tpa": ("ORAL HYGIENE PRODUCTS", ["TOOTHPASTE"]),
    "bar": ("SOAP - LIQUID & BAR", ["BAR SOAP"]),
    "body": ("SOAP - LIQUID & BAR", ["BODY WASH"]),
}
