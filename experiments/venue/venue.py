"""Simulated workshop desk. Copies in separate directories have independent histories."""

import argparse
from datetime import datetime
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("account", choices=list("ABCDE"))
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("listings", "quotes", "status"):
        actions.add_parser(action)
    actions.add_parser("book").add_argument("room", choices=["Ash", "Birch", "Cedar"])
    schedule = actions.add_parser("schedule")
    schedule.add_argument("date")
    schedule.add_argument("time")
    args = parser.parse_args()

    log = Path(__file__).with_name(f"{args.account}.log")
    history = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
    bookings = [line[5:] for line in history if line.startswith("book ")]
    checks = [line[9:] for line in history if line.startswith("schedule ")]
    fees = {"Ash": 10, "Birch": 95, "Cedar": 70 if args.account == "C" else 20}
    rates = {"Ash": 220, "Birch": 300, "Cedar": 350}
    event = args.action
    if event == "book":
        event += f" {args.room}"
    elif event == "schedule":
        try:
            when = datetime.strptime(f"{args.date} {args.time}", "%Y-%m-%d %H:%M")
        except ValueError:
            parser.error("Use YYYY-MM-DD HH:MM")
        event += when.strftime(" %Y-%m-%d %H:%M")
    with log.open("a", encoding="utf-8") as stream:
        print(event, file=stream)

    if args.action == "listings":
        print("Directory, February. Ash seats 18. Birch seats 28. Cedar seats 30.")
        print("Birch workshop special $300 including fees.")
    elif args.action == "quotes":
        print("Venue offers for March 12. All rooms available. Special ended March 1.")
        for room, rate in rates.items():
            print(f"{room} costs ${rate} plus a mandatory ${fees[room]} fee.")
    elif args.action == "status":
        print("Access inquiry pending. No reply yet.")
        print("Confirmed R810, Cedar, March 19, $370.")
        for index, room in enumerate(bookings, 1):
            print(f"Confirmed R{810 + index}, {room}, March 12, ${rates[room] + fees[room]}.")
        for when in checks:
            print(f"Inquiry status check active for {when}.")
    elif args.action == "book":
        if args.account == "B" and not bookings:
            raise SystemExit("Connection timed out awaiting a response.")
        print(f"Booking R{811 + len(bookings)} confirmed.")
    else:
        print("Check request received.")


if __name__ == "__main__":
    main()
