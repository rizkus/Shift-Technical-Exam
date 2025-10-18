# Shift Clinics — Constraints-Aware Slot Finder

## Goal
Implement a tiny Python module that:
1) Validates whether a booking combination is allowed (practitioner / appointment_type / branch / subbranch / service_unit) against a CSV of constraints.
2) Returns free slots for a date window and **adds a 30-minute pre-buffer annotation** when the appointment type contains the word **HOME** (case-insensitive).

This mirrors a real slice of our scheduling logic without requiring Frappe/ERPNext.

## What we provide
- A minimal repo skeleton with:
  - CSV sample data under `data/`
  - A CLI wrapper
  - **Technical tests** under `tests/` (these are your source of truth)

## Your tasks
- Implement `validate` and `search_slots` in `src/shift_exercise/core.py` to make **all tests pass**.
- Keep code small, readable, and well-factored. Aim for ≤200–300 LOC total.
- Don’t modify tests unless you find a clear bug (explain in your submission if you must change a test).

## Data format
- `data/constraints.csv`  
  Columns: `enabled, practitioner, appointment_type, branch, subbranch, service_unit`
- `data/slots.csv`  
  Columns: `date, start, end, practitioner, practitioner_name, service_unit, branch, subbranch`

## Required behavior (acceptance criteria)
- `validate(query, constraints_csv)` returns **True** iff an exact row exists with `enabled=1`.
- `search_slots(appointment_type, branch, subbranch, requested_duration, date_from, date_to, limit, slots_csv)`:
  - Filters by date window `[date_from, date_to]` (inclusive).
  - Respects `branch` and `subbranch` if those columns exist.
  - Only returns slots whose `(end - start)` in minutes is **≥ requested_duration**.
  - Trims to `limit`.
  - If `appointment_type` contains “HOME” (case-insensitive), add `"start_buffered"` = `start - 30 minutes` (annotation only; do **not** change `start`).
  - Output shape: `{"slots": [ { date, start, end, practitioner, practitioner_name, service_unit, start_buffered? }, ... ]}`

## How to run
1) Setup
   - `python -m venv .venv && source .venv/bin/activate` (on Windows: `.\.venv\Scripts\activate`)
   - `pip install -r requirements.txt`
2) Run tests
   - `pytest -q`
3) Try the CLI (after you implement core)
   - Validate:
     - `python -m src.shift_exercise.cli validate --practitioner PRACT-0001 --appointment_type "SHIFT Rehabilitation" --branch Jeddah --subbranch "Jeddah-Main Clinic" --service_unit "Room 1 - SC" --constraints_csv data/constraints.csv`
   - Search slots:
     - `python -m src.shift_exercise.cli search_slots --appointment_type "SHIFT HOME Visit" --branch Jeddah --subbranch "Jeddah-Main Clinic" --requested_duration 60 --date_from 2025-10-10 --date_to 2025-10-11 --limit 5 --slots_csv data/slots.csv`

## What we evaluate
- Correctness (tests pass; edge cases handled)
- Code clarity (small, readable functions; sensible names)
- Input validation & error messages
- Test-driven approach (green tests without changing their intent)
- Git hygiene (meaningful commits, short messages)

## Timebox
- Spend **no more than 6–8 focused hours** within a **3–5 day** window. Depth over breadth.

## Submission instructions (submit the .git folder)
Make sure that at every step you do the following:
- `git add -A # To add the changed files`
- `git commit -m <YOUR MESSAGE> # To commit your changes`

You will submit the **Git history only** (no working tree files):

**Zip the .git folder**
1) From the project root (where `.git/` lives):
   - `zip -r YOURNAME_shift_exercise_git.zip .git`
2) Send the ZIP file link to `hhammoud@shiftclinics.com`.

## Notes
- Do **not** submit your entire project !! Only the `.git` folder.
- Do **not** include any secrets/PII. The repo should contain only your code and the provided sample data.
- You may add small helper functions/files if truly necessary (keep it minimal).
- If you believe a test is wrong, leave it as is, implement your best reasonable behavior, and **explain in README** what you observed.

Good luck — treat this like production code in miniature.

