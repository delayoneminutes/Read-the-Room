#!/usr/bin/env python3
"""Explicit-zone clock; optional caller-scoped invocation history."""
import argparse
import datetime as dt
import json
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timezone", required=True, help="User IANA timezone")
    parser.add_argument("--state-file", type=Path, help="Optional chat-specific history path")
    args = parser.parse_args()
    try:
        zone = ZoneInfo(args.timezone)
    except ZoneInfoNotFoundError:
        parser.error("Unknown IANA timezone")
    now = dt.datetime.now(zone)
    result = {"timezone_used": args.timezone, "current_datetime_iso": now.isoformat(),
              "weekday": now.strftime("%A"), "minutes_since_last_skill_call": None}
    if args.state_file:
        try:
            previous = dt.datetime.fromisoformat(json.loads(args.state_file.read_text())["timestamp"])
            if previous.tzinfo is None:
                raise ValueError("Naive timestamp")
            elapsed = (now.timestamp() - previous.timestamp()) / 60
            if elapsed >= 0:
                result["minutes_since_last_skill_call"] = round(elapsed, 2)
        except (FileNotFoundError, ValueError, KeyError, TypeError):
            pass
        args.state_file.parent.mkdir(parents=True, exist_ok=True)
        args.state_file.write_text(json.dumps({"timestamp": now.isoformat()}))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
