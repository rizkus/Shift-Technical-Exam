from __future__ import annotations

"""
Implement these two functions to pass the tests:

validate(query, constraints_csv) -> bool
    Return True iff an exact row exists in constraints_csv with enabled=1
    matching (practitioner, appointment_type, branch, subbranch, service_unit).

search_slots(appointment_type, branch, subbranch, requested_duration, date_from, date_to, limit, slots_csv) -> dict
    Return {"slots": [...]} where each slot is a dict containing:
      date, start, end, practitioner, practitioner_name, service_unit
    - Filter by inclusive date window if provided.
    - Filter by branch and subbranch (when columns exist).
    - Only keep slots whose duration (end-start) in minutes >= requested_duration.
    - Truncate to `limit`.
    - If appointment_type contains "HOME" (case-insensitive), also include
      key "start_buffered" which is start time minus 30 minutes (same date).
      
"""


from dataclasses import dataclass
from typing import Dict, List
import pandas as pd
from datetime import datetime, timedelta


@dataclass(frozen=True)
class BookingQuery:
    practitioner: str
    appointment_type: str
    branch: str
    subbranch: str
    service_unit: str


def validate(query: BookingQuery, constraints_csv: str) -> bool:

    df = pd.read_csv(constraints_csv)
    df_enabled = df[df.get("enabled") == 1]

    mask = (
        (df_enabled["practitioner"] == query.practitioner)
        & (df_enabled["appointment_type"] == query.appointment_type)
        & (df_enabled["branch"] == query.branch)
        & (df_enabled["subbranch"] == query.subbranch)
        & (df_enabled["service_unit"] == query.service_unit)
    )
    return bool(mask.any())


def search_slots(
    appointment_type: str,
    branch: str,
    subbranch: str,
    requested_duration: int,
    date_from: str | None,
    date_to: str | None,
    limit: int,
    slots_csv: str,
) -> Dict[str, List[Dict]]:

    df = pd.read_csv(slots_csv)

    df["date"] = pd.to_datetime(df["date"], dayfirst=False, errors="coerce")
    df["start"] = pd.to_datetime(
        df["start"], format="%H:%M:%S", errors="coerce").dt.time
    df["end"] = pd.to_datetime(
        df["end"], format="%H:%M:%S", errors="coerce").dt.time

    if "branch" in df.columns:
        df = df[df["branch"] == branch]
    if "subbranch" in df.columns:
        df = df[df["subbranch"] == subbranch]

    if date_from:
        df = df[df["date"] >= pd.to_datetime(date_from, errors="coerce")]
    if date_to:
        df = df[df["date"] <= pd.to_datetime(date_to, errors="coerce")]

    def duration_minutes(row):
        if pd.isna(row["start"]) or pd.isna(row["end"]):
            return 0
        start_dt = datetime.combine(datetime.today(), row["start"])
        end_dt = datetime.combine(datetime.today(), row["end"])
        return (end_dt - start_dt).total_seconds() / 60

    df["duration_min"] = df.apply(duration_minutes, axis=1)
    df = df[df["duration_min"] >= requested_duration]

    df = df.sort_values(["date", "start"]).head(limit)

    slots = []
    home_flag = "HOME" in appointment_type.upper()

    for _, row in df.iterrows():
        slot = {
            "date": row["date"].strftime("%Y-%m-%d"),
            "start": row["start"].strftime("%H:%M:%S"),
            "end": row["end"].strftime("%H:%M:%S"),
            "practitioner": row["practitioner"],
            "practitioner_name": row["practitioner_name"],
            "service_unit": row["service_unit"],
        }

        if home_flag:
            buffered = datetime.combine(
                row["date"], row["start"]) - timedelta(minutes=30)
            slot["start_buffered"] = buffered.strftime("%H:%M:%S")

        slots.append(slot)

    return {"slots": slots}
