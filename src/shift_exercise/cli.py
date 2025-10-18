import argparse
import json
from .core import BookingQuery, validate, search_slots


def main():
    p = argparse.ArgumentParser(prog="shift-cli")
    sub = p.add_subparsers(dest="cmd", required=True)

    pv = sub.add_parser("validate")
    pv.add_argument("--practitioner", required=True)
    pv.add_argument("--appointment_type", required=True)
    pv.add_argument("--branch", required=True)
    pv.add_argument("--subbranch", required=True)
    pv.add_argument("--service_unit", required=True)
    pv.add_argument("--constraints_csv", default="data/constraints.csv")

    ps = sub.add_parser("search_slots")
    ps.add_argument("--appointment_type", required=True)
    ps.add_argument("--branch", required=True)
    ps.add_argument("--subbranch", required=True)
    ps.add_argument("--requested_duration", type=int, default=60)
    ps.add_argument("--date_from")
    ps.add_argument("--date_to")
    ps.add_argument("--limit", type=int, default=200)
    ps.add_argument("--slots_csv", default="data/slots.csv")

    args = p.parse_args()
    if args.cmd == "validate":
        ok = validate(
            BookingQuery(
                practitioner=args.practitioner,
                appointment_type=args.appointment_type,
                branch=args.branch,
                subbranch=args.subbranch,
                service_unit=args.service_unit,
            ),
            constraints_csv=args.constraints_csv,
        )
        print("ALLOWED" if ok else "BLOCKED")
    else:
        res = search_slots(
            appointment_type=args.appointment_type,
            branch=args.branch,
            subbranch=args.subbranch,
            requested_duration=args.requested_duration,
            date_from=args.date_from,
            date_to=args.date_to,
            limit=args.limit,
            slots_csv=args.slots_csv,
        )
        print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()

