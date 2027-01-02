#!/usr/bin/env python3
"""Condense DNS Propagation Checker dataset items into one summary per row."""

import argparse
import json
import sys


def label(result):
    name = result.get("resolverName")
    return f"{name} ({result['resolverIp']})" if name else result["resolverIp"]


def summarize(row, wanted):
    groups = {}
    unanswered = []
    for result in row["resolverResults"]:
        if result["status"] != "answered":
            unanswered.append(
                {
                    "server": label(result),
                    "status": result["status"],
                    "error": result.get("errorMessage"),
                }
            )
            continue
        answers = sorted({value.strip() for value in result.get("answers", [])})
        key = (result.get("responseCode"), tuple(answers))
        group = groups.setdefault(
            key,
            {"responseCode": key[0], "answers": answers, "servers": [], "maxTtlSeconds": None},
        )
        group["servers"].append(label(result))
        ttl = result.get("ttlSeconds")
        if ttl is not None:
            group["maxTtlSeconds"] = max(ttl, group["maxTtlSeconds"] or 0)
    keys = ("domain", "recordType", "propagationStatus", "expectedStatus", "expectedValues")
    summary = {key: row[key] for key in keys if key in row}
    summary["answerGroups"] = sorted(groups.values(), key=lambda g: -len(g["servers"]))
    summary["unanswered"] = unanswered
    if wanted:
        found = {"present": [], "missing": []}
        for group in summary["answerGroups"]:
            has_all = wanted <= set(group["answers"])
            found["present" if has_all else "missing"].extend(group["servers"])
        summary["contains"] = {"values": sorted(wanted), **found}
    return summary


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Exit codes: 0 summary printed, 1 no matching rows, 2 bad usage or unreadable input.",
    )
    parser.add_argument("items", help="JSON array of dataset items, or - for stdin")
    parser.add_argument("--domain", help="keep rows for this checked name")
    parser.add_argument("--record-type", help="keep rows of this record type")
    parser.add_argument(
        "--contains",
        action="append",
        default=[],
        metavar="VALUE",
        help="report which DNS servers return this exact value; repeat to require several",
    )
    args = parser.parse_args()
    try:
        if args.items == "-":
            rows = json.load(sys.stdin)
        else:
            with open(args.items, encoding="utf-8") as file:
                rows = json.load(file)
        if not isinstance(rows, list):
            raise ValueError("expected a JSON array of dataset items")
        wanted = {value.strip() for value in args.contains}
        summaries = [
            summarize(row, wanted)
            for row in rows
            if (not args.domain or row["domain"].lower() == args.domain.lower())
            and (not args.record_type or row["recordType"] == args.record_type.upper())
        ]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"Cannot read dataset items: {error!r}", file=sys.stderr)
        return 2
    print(json.dumps({"rows": summaries}, indent=2, ensure_ascii=False))
    if not summaries:
        print("No matching rows.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
