import sys
from pathlib import Path
import json

# Ensure we can import src.* without packaging
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.shift_exercise.core import BookingQuery, validate, search_slots  # noqa: E402

DATA = ROOT / "data"
C = str(DATA / "constraints.csv")
S = str(DATA / "slots.csv")


def test_validate_true():
    q = BookingQuery(
        practitioner="PRACT-0001",
        appointment_type="SHIFT Rehabilitation",
        branch="Jeddah",
        subbranch="Jeddah-Main Clinic",
        service_unit="Room 1 - SC",
    )
    assert validate(q, C) is True


def test_validate_false_different_practitioner():
    q = BookingQuery(
        practitioner="PRACT-0002",
        appointment_type="SHIFT Rehabilitation",
        branch="Jeddah",
        subbranch="Jeddah-Main Clinic",
        service_unit="Room 1 - SC",
    )
    assert validate(q, C) is False


def test_search_basic_limit_and_date_window():
    res = search_slots(
        appointment_type="SHIFT Rehabilitation",
        branch="Jeddah",
        subbranch="Jeddah-Main Clinic",
        requested_duration=60,
        date_from="2025-10-10",
        date_to="2025-10-11",
        limit=1,
        slots_csv=S,
    )
    assert isinstance(res, dict)
    assert "slots" in res
    assert len(res["slots"]) == 1


def test_home_adds_buffer_and_is_30min_prior():
    res = search_slots(
        appointment_type="SHIFT HOME Visit",
        branch="Jeddah",
        subbranch="Jeddah-Main Clinic",
        requested_duration=60,
        date_from="2025-10-10",
        date_to="2025-10-10",
        limit=5,
        slots_csv=S,
    )
    assert res["slots"], "Expected at least one slot"
    slot = res["slots"][0]
    assert "start_buffered" in slot
    # For the first slot on 2025-10-10, start=10:00:00 -> buffered=09:30:00
    if slot["start"] == "10:00:00":
        assert slot["start_buffered"] == "09:30:00"


def test_duration_filter_excludes_shorter_slots():
    # 2025-10-11 has a 45-min slot; should be excluded for requested_duration=60
    res = search_slots(
        appointment_type="SHIFT Rehabilitation",
        branch="Jeddah",
        subbranch="Jeddah-Main Clinic",
        requested_duration=60,
        date_from="2025-10-11",
        date_to="2025-10-11",
        limit=10,
        slots_csv=S,
    )
    for s in res["slots"]:
        assert not (s["date"] == "2025-10-11" and s["start"] == "10:00:00" and s["end"] == "10:45:00")


def test_branch_and_subbranch_filter():
    # Includes 2025-10-12 with Riyadh; ensure it is filtered out when branch=Jeddah
    res = search_slots(
        appointment_type="SHIFT Rehabilitation",
        branch="Jeddah",
        subbranch="Jeddah-Main Clinic",
        requested_duration=60,
        date_from="2025-10-10",
        date_to="2025-10-12",
        limit=50,
        slots_csv=S,
    )
    assert all(s.get("date") != "2025-10-12" for s in res["slots"])
