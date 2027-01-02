---
name: dns-propagation-checker
description: "Checks DNS propagation and DNS records by asking 10 public DNS servers (resolvers), or DNS servers you choose, through an Apify Actor, and returns each DNS server's answer, TTL, and response time. Use when the user wants to confirm that a DNS change (A, AAAA, CNAME, MX, NS, TXT) has propagated, verify a domain verification, SPF, or DMARC TXT record, look up DNS records or PTR reverse DNS for a list of domains or IPv4 addresses, or compare specific DNS servers by IP address before or after a DNS provider migration."
---

# DNS Propagation Checker

Runs the Apify Actor [DNS Propagation Checker](https://apify.com/maximedupre/dns-propagation-checker?fpr=qn4m5w). One dataset row is one check: one name and one record type, with the answer or error of every DNS server. By default these are 10 public DNS servers, also called resolvers. The Actor only reads DNS.

Needs `APIFY_TOKEN` in the environment, plus `curl`, `jq`, and `python3`.

## Run the Actor

Every use case runs these steps with its own `input.json`.

1. Write `input.json`. `domains` and `recordTypes` are required, and every record type is checked for every domain. All fields: [input schema](https://apify.com/maximedupre/dns-propagation-checker/input-schema?fpr=qn4m5w).
2. Start the run, once. Each saved row is charged and each run has a start charge ([pricing](https://apify.com/maximedupre/dns-propagation-checker/pricing?fpr=qn4m5w)). Set `MAX_COST_USD` to cap the spend of one run, or leave it unset. The block saves the run id to `run_id.txt` and prints it.

```bash
rm -f run_id.txt
run=$(curl -sS --fail-with-body -X POST \
  "https://api.apify.com/v2/acts/maximedupre~dns-propagation-checker/runs${MAX_COST_USD:+?maxTotalChargeUsd=$MAX_COST_USD}" \
  -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" --data @input.json) || echo "$run" >&2
jq -r '.data.id // empty' <<<"$run" | tee run_id.txt
```

3. Wait for the run and fetch its rows. If the command is cut off or ends without a final status, run this same block again: it resumes the saved run, while repeating step 2 would start a second paid run.

```bash
api=https://api.apify.com/v2
auth="Authorization: Bearer $APIFY_TOKEN"
run_id=$(cat run_id.txt)
rm -f items.json
while [ -n "$run_id" ]; do
  run=$(curl -sS --fail-with-body --retry 5 "$api/actor-runs/$run_id?waitForFinish=60" -H "$auth") || { echo "$run" >&2; break; }
  case $(jq -r .data.status <<<"$run") in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT)
      jq '.data | {id, status, statusMessage}' <<<"$run"
      curl -sS --fail-with-body --retry 5 -o items.json -H "$auth" \
        "$api/datasets/$(jq -r .data.defaultDatasetId <<<"$run")/items?format=json"
      jq length items.json
      break ;;
  esac
  sleep 5
done
```

4. Check that the run is complete. Expect one row per name and record type, after repeats are merged. Keep the rows you got even when `status` is not `SUCCEEDED`. When rows are missing, or there are none, read `statusMessage` and the log, which name the skipped entries, unsaved checks, and unusable DNS servers:

```bash
curl -sS -H "Authorization: Bearer $APIFY_TOKEN" "https://api.apify.com/v2/actor-runs/$(cat run_id.txt)/log"
```

Integration details: [API tab](https://apify.com/maximedupre/dns-propagation-checker/api?fpr=qn4m5w).

5. Summarize the rows. Run the script, do not read it:

```bash
python3 scripts/summarize.py items.json
```

The path is relative to this skill folder. For each row it prints the statuses, the distinct answers with the DNS servers that gave each and their highest TTL, and the DNS servers that did not answer. Options: `--domain NAME` and `--record-type TYPE` keep only matching rows, and `--contains VALUE` (repeatable) lists which DNS servers do and do not return that value.

## Confirm that a DNS change has propagated

For a moved site, a new mail provider, new authoritative DNS servers, or a new verification record.

1. Write `input.json` with the name that changed, its record type, and the new values if the user knows them:

```json
{
  "domains": ["example.com"],
  "recordTypes": ["A"],
  "expectedAnswers": [
    { "domain": "example.com", "recordType": "A", "expectedValues": ["203.0.113.10"] }
  ]
}
```

`expectedAnswers` is optional. `expectedAnswers[].domain` must repeat the entry in `domains` character for character, or the values are not compared. Read [references/record-values.md](references/record-values.md) before writing expected values for any type other than `A`.

2. [Run the Actor](#run-the-actor).
3. Judge each row:
   - `expectedStatus: "match"`: every DNS server returns exactly the expected values. The change has reached all the DNS servers checked.
   - `mismatch`: at least one DNS server returns a different set. Report which, from `answerGroups`.
   - `incomplete`: at least one DNS server did not answer. Judge the ones that did, and report the others as unchecked, not as outdated.
   - No expected values: `propagationStatus` is `consistent`, `inconsistent`, or `incomplete`. `consistent` shows agreement, not that the new value is live, so compare the answer itself with what the user intended.
4. For TXT records, or any name where other records sit beside the new one, run the summary with `--contains` instead of relying on `expectedStatus`, which requires the whole set to be equal:

```bash
python3 scripts/summarize.py items.json --record-type TXT --contains "google-site-verification=abc123"
```

The record has propagated when `missing` is empty and `unanswered` is empty.

5. Report the DNS servers that have the new value and the ones that do not. A DNS server with an old answer can keep it for up to its `maxTtlSeconds`, so tell the user to run again after that. When `maxTtlSeconds` is `null`, as for a record that is not visible yet (empty `answers` or `NXDOMAIN`), the result gives no wait time: say that it is unknown and offer to run again later.

## Look up and audit DNS records for many names

For an inventory before a migration, a mail setup check (`MX`, SPF, DMARC), or reverse DNS of IPv4 addresses.

1. Write `input.json`:

```json
{
  "domains": ["example.com", "_dmarc.example.com"],
  "recordTypes": ["MX", "TXT", "NS"]
}
```

- SPF is a `TXT` record on the domain. DMARC is a `TXT` record on `_dmarc.<domain>`.
- Web addresses and email addresses are accepted and read as their host name or domain. Add `"checkRootDomain": true` to check `example.com` when the entry is `shop.example.com`. Leave it off for names like `_dmarc.example.com`, which it would cut down to the root domain.
- For reverse DNS, use `"recordTypes": ["PTR"]` with IPv4 addresses in `domains`.

2. [Run the Actor](#run-the-actor).
3. For each row, take the values from `answerGroups`. An empty `answers` list with `NOERROR` means the name has no record of that type. `NXDOMAIN` means the name does not exist.
4. Report one line per name and record type, and flag rows with more than one answer group or any `unanswered` DNS server.

## Compare specific DNS servers

For checking a new DNS provider before switching the domain to it, testing your own public DNS server, or asking the domain's authoritative DNS servers what the source of truth is.

1. Get the public IP address of each DNS server. `resolverIps` takes addresses, not host names. For authoritative DNS servers, first run with `"recordTypes": ["NS"]` on the root domain, then with `"recordTypes": ["A"]` on the host names it returned.
2. Write `input.json`. The list replaces the 10 default DNS servers, so keep public ones in it to compare against. In this example, replace `9.9.9.9` with the addresses of the DNS servers being tested, and keep `8.8.8.8` and `1.1.1.1` for comparison:

```json
{
  "domains": ["example.com", "www.example.com"],
  "recordTypes": ["A", "MX"],
  "resolverIps": ["9.9.9.9", "8.8.8.8", "1.1.1.1"]
}
```

`expectedAnswers` works here too.

3. [Run the Actor](#run-the-actor).
4. Compare by IP address in `answerGroups`: entered DNS servers have no name. One answer group and no `unanswered` DNS server means they all agree. An authoritative DNS server asked about a domain it does not host returns an error such as `DNS REFUSED.`.

## Gotchas

- `inconsistent` is not proof of a pending change. CDNs and load balancers give different DNS servers different addresses on purpose. Use expected values, or check that every answer belongs to the intended provider.
- A DNS server that says the domain does not exist counts as `answered`, so a row can be `consistent` while every DNS server says `NXDOMAIN`. Read `responseCode` and `answers` before reporting success. A DNS server that filters sites can also send `NXDOMAIN` for a domain it blocks.
- Rows are not in input order. Match them by `domain` and `recordType`. `domain` is the name that was checked, which can differ from the entry.
- Private and reserved DNS server addresses, such as `192.168.1.1`, cannot be queried.
- `DS` and `DNSKEY` can be read, but DNSSEC chains are not validated.
- `responseTimeMs` includes opening a new connection through the network, so do not present it as the DNS server's speed.
- The default DNS servers are a sample of the public ones, not every DNS server or country.
