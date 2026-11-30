#!/usr/bin/env python3
"""Turn the cleaned hotel bookings into a star schema for the Power BI model in powerbi/.

Usage:
    python scripts/build_star.py

Reads data/hotel_bookings.csv.gz and data/country_names.csv, applies the same cleaning as the notebook
(drop 'company' and 'agent', fill missing children and country, remove negative or impossible daily rates and
bookings with no guests), then writes star/: one fact table at booking grain and small dimensions.
The fact is gzipped with a fixed timestamp, so the same input always gives byte-identical output.
"""
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
STAR = REPO / "star"

LEAD_BANDS = [(1, "0-7 days", 0, 7), (2, "8-30 days", 8, 30), (3, "31-90 days", 31, 90),
              (4, "91-180 days", 91, 180), (5, "181-365 days", 181, 365), (6, "Over 365 days", 366, 10_000)]
REQUEST_BANDS = [(1, "None"), (2, "1"), (3, "2"), (4, "3 or more")]
STATUS_ORDER = {"Check-Out": 1, "Canceled": 2, "No-Show": 3}


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.drop(columns=["company", "agent"]).copy()
    df["children"] = df["children"].fillna(0).astype(int)
    df["country"] = df["country"].fillna("Unknown")
    guests = df["adults"] + df["children"] + df["babies"]
    df = df[(df["adr"] >= 0) & (df["adr"] < 5000) & (guests > 0)].copy()
    df["arrival_date"] = pd.to_datetime(
        df["arrival_date_year"].astype(str) + "-" + df["arrival_date_month"] + "-" + df["arrival_date_day_of_month"].astype(str),
        format="%Y-%B-%d")
    return df.reset_index(drop=True)


def lead_band_id(days: pd.Series) -> pd.Series:
    out = pd.Series(0, index=days.index)
    for band_id, _, low, high in LEAD_BANDS:
        out[(days >= low) & (days <= high)] = band_id
    return out


def build(df: pd.DataFrame, country_names: pd.DataFrame) -> dict[str, pd.DataFrame]:
    nights = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    requests = df["total_of_special_requests"].clip(upper=3)
    df = df.assign(guest_type=df["is_repeated_guest"].map({1: "Repeat", 0: "First-time"}))

    def dimension(column, name):
        """Sorted distinct values with an integer surrogate key starting at 1."""
        values = sorted(df[column].unique())
        return pd.DataFrame({f"{name}_id": range(1, len(values) + 1), name: values})

    dims = {name: dimension(column, name) for column, name in [
        ("hotel", "hotel"), ("market_segment", "market_segment"), ("distribution_channel", "distribution_channel"),
        ("deposit_type", "deposit_type"), ("customer_type", "customer_type"), ("guest_type", "guest_type")]}
    country_codes = sorted(df["country"].unique())
    dim_country = (pd.DataFrame({"country_id": range(1, len(country_codes) + 1), "country_code": country_codes})
                   .merge(country_names, on="country_code", how="left"))
    dim_status = pd.DataFrame({"status_id": list(STATUS_ORDER.values()), "reservation_status": list(STATUS_ORDER)})

    def key(column, dim, name):
        return df[column].map(dict(zip(dim[name], dim[f"{name}_id"])))

    fact = pd.DataFrame({
        "booking_id": range(1, len(df) + 1),
        "hotel_id": key("hotel", dims["hotel"], "hotel"),
        "arrival_date_key": df["arrival_date"].dt.strftime("%Y%m%d").astype(int),
        "lead_time_days": df["lead_time"],
        "lead_band_id": lead_band_id(df["lead_time"]),
        "is_canceled": df["is_canceled"],
        "status_id": df["reservation_status"].map(STATUS_ORDER),
        "nights": nights,
        "guests": df["adults"] + df["children"] + df["babies"],
        "country_id": df["country"].map(dict(zip(dim_country["country_code"], dim_country["country_id"]))),
        "market_segment_id": key("market_segment", dims["market_segment"], "market_segment"),
        "distribution_channel_id": key("distribution_channel", dims["distribution_channel"], "distribution_channel"),
        "deposit_type_id": key("deposit_type", dims["deposit_type"], "deposit_type"),
        "customer_type_id": key("customer_type", dims["customer_type"], "customer_type"),
        "guest_type_id": key("guest_type", dims["guest_type"], "guest_type"),
        "requests_band_id": requests + 1,
        "booking_changes": df["booking_changes"],
        "adr": df["adr"].round(2),
        "stay_value": (df["adr"] * nights).round(2),
    })

    days = pd.date_range(df["arrival_date"].min(), df["arrival_date"].max(), freq="D")
    dim_date = pd.DataFrame({
        "date_key": days.strftime("%Y%m%d").astype(int),
        "date": days.date,
        "year": days.year,
        "quarter": "Q" + days.quarter.astype(str) + " " + days.year.astype(str),
        "quarter_key": days.year * 10 + days.quarter,
        "month_number": days.month,
        "month_name": days.month_name(),
        "month_short": days.strftime("%b"),
        "year_month": days.strftime("%b %Y"),
        "year_month_key": days.year * 100 + days.month,
        "month_start": days.to_period("M").to_timestamp().date,
        "day_name": days.day_name(),
        "day_of_week": days.dayofweek + 1,
    })

    return {
        "fact_booking": fact,
        "dim_date": dim_date,
        **{f"dim_{name}": table for name, table in dims.items()},
        "dim_country": dim_country,
        "dim_lead_band": pd.DataFrame(LEAD_BANDS, columns=["lead_band_id", "lead_band", "min_days", "max_days"]),
        "dim_requests_band": pd.DataFrame(REQUEST_BANDS, columns=["requests_band_id", "requests_band"]),
        "dim_status": dim_status,
    }


def main() -> None:
    raw = pd.read_csv(REPO / "data" / "hotel_bookings.csv.gz")
    names = pd.read_csv(REPO / "data" / "country_names.csv", keep_default_na=False)
    tables = build(clean(raw), names)
    STAR.mkdir(exist_ok=True)
    for name, table in tables.items():
        if name == "fact_booking":
            table.to_csv(STAR / f"{name}.csv.gz", index=False, lineterminator="\n",
                         compression={"method": "gzip", "mtime": 0})
        else:
            table.to_csv(STAR / f"{name}.csv", index=False, lineterminator="\n")
    fact = tables["fact_booking"]
    print(f"{len(fact):,} bookings, {fact['is_canceled'].sum():,} cancelled; {len(tables) - 1} dimensions written to {STAR}")


if __name__ == "__main__":
    main()
