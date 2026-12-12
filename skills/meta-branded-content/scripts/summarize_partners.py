#!/usr/bin/env python3
"""Rank partners in Meta Branded Content dataset rows.

Reads a JSON array of dataset rows (file path, or - for stdin) and prints a
JSON array on stdout, one object per partner, sorted by partnership count:
{"handle", "name", "partnerships", "platforms", "latestPublishedAt", "exampleUrl"}.

--by creator (default) ranks row creators; --by brand ranks brandPartners.
Exit codes: 0 success, 1 unreadable or invalid input, 2 bad arguments.
"""
import argparse
import json
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("rows", help="path to the dataset items JSON, or - for stdin")
    parser.add_argument("--by", choices=["creator", "brand"], default="creator")
    args = parser.parse_args()
    try:
        if args.rows == "-":
            rows = json.load(sys.stdin)
        else:
            with open(args.rows, encoding="utf-8") as f:
                rows = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"cannot read rows: {e}", file=sys.stderr)
        return 1
    if not isinstance(rows, list):
        print("input must be a JSON array of dataset rows", file=sys.stderr)
        return 1
    partners = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        people = [row.get("creator") or {}] if args.by == "creator" else row.get("brandPartners") or []
        for p in people:
            key = p.get("handle") or p.get("name")
            if not key:
                continue
            entry = partners.setdefault(key, {"handle": p.get("handle"), "name": p.get("name"), "partnerships": 0,
                                              "platforms": set(), "latestPublishedAt": None, "exampleUrl": None})
            entry["partnerships"] += 1
            if row.get("platform"):
                entry["platforms"].add(row["platform"])
            date = row.get("publishedAt")
            if date and (entry["latestPublishedAt"] is None or date > entry["latestPublishedAt"]):
                entry["latestPublishedAt"] = date
                entry["exampleUrl"] = row.get("contentUrl")
            elif entry["exampleUrl"] is None:
                entry["exampleUrl"] = row.get("contentUrl")
    result = sorted(partners.values(), key=lambda e: (-e["partnerships"], e["handle"] or ""))
    for e in result:
        e["platforms"] = sorted(e["platforms"])
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
