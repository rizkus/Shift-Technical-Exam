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
    # TODO: implement
    raise NotImplementedError
