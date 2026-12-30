#!/usr/bin/env python3
"""Draw giveaway winners from instagram-comments-export dataset items.

Keeps one entry per commenter username, drops the post owner, and draws
winners with a seeded random generator so the draw can be repeated.
Prints JSON on stdout: {"entrants": int, "seed": int, "winners": [...]}.
Exit codes: 0 success, 1 bad input data or nonpositive winner count,
2 invalid command arguments or fewer entrants than winners.
"""
import argparse
import json
import random
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("items", help="Path to the dataset items JSON array")
    parser.add_argument("--winners", type=int, default=1, help="How many winners to draw (default 1)")
    parser.add_argument("--seed", type=int, required=True, help="Random seed; report it so others can repeat the draw")
    parser.add_argument("--keep-owner", action="store_true", help="Keep comments by the post owner")
    args = parser.parse_args()

    try:
        with open(args.items, encoding="utf-8") as f:
            items = json.load(f)
        if not isinstance(items, list):
            raise ValueError("items file must hold a JSON array")
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    if args.winners < 1:
        print("error: --winners must be at least 1", file=sys.stderr)
        return 1

    entrants = {}
    for item in sorted(
        (i for i in items if isinstance(i, dict) and i.get("type") == "comment"),
        key=lambda i: i.get("postedAt", ""),
    ):
        username = (item.get("owner") or {}).get("username")
        if not username or username in entrants:
            continue
        if not args.keep_owner and username == item.get("postOwnerUsername"):
            continue
        entrants[username] = {
            "username": username,
            "text": item.get("text"),
            "postedAt": item.get("postedAt"),
            "postUrl": item.get("postUrl"),
        }

    names = sorted(entrants)
    if len(names) < args.winners:
        print(f"error: {len(names)} entrants, {args.winners} winners requested", file=sys.stderr)
        return 2
    picked = random.Random(args.seed).sample(names, args.winners)
    json.dump({"entrants": len(names), "seed": args.seed, "winners": [entrants[n] for n in picked]}, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
