#!/usr/bin/env python3
"""Extract a bounded OpenAlex Awards API pilot, retaining documented award fields.

Uses Python's standard library only. No key is written to disk or stdout.
Read the functions in order: API -> normalize -> deduplicate -> save.
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ENDPOINT = "https://api.openalex.org/awards"

def finite_number(value):
    """Preserve true zero as zero; missing/invalid values become null."""
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) else None

def as_dict(value):
    return value if isinstance(value, dict) else {}

def as_list(value):
    return value if isinstance(value, list) else []

def country_code(value):
    value = str(value or "").upper()
    return value if re.fullmatch(r"[A-Z]{2}", value) else None

def normalize_award(award):
    """Convert one nested award record to one compact, auditable dashboard row."""
    funder = as_dict(award.get("funder"))
    scope = as_dict(award.get("research_scope"))
    topic = as_dict(award.get("primary_topic"))
    institutions = [i for i in as_list(award.get("institution_awarded")) if isinstance(i, dict)]
    recipient_countries = [i for i in as_list(award.get("recipient_countries")) if isinstance(i, dict)]
    matched_codes = sorted({c for i in institutions if (c := country_code(i.get("country_code")))})
    reported_codes = sorted({c for i in recipient_countries if (c := country_code(i.get("country_code")))})
    if len(reported_codes) == 1:
        country, basis = reported_codes[0], "Award recipient geography"
    elif len(reported_codes) > 1:
        country, basis = "Multiple", "Multiple recipient countries"
    elif len(matched_codes) == 1:
        country, basis = matched_codes[0], "Matched institution location"
    elif len(matched_codes) > 1:
        country, basis = "Multiple", "Multiple institution countries"
    else:
        country, basis = None, None
    parents = as_list(award.get("parent_awards"))
    # Do not sum recorded sub-award or component amounts with their parents.
    child_award = any(isinstance(p, dict) and p.get("relationship") in ("sub_award", "component") for p in parents)
    return {
        "id": award.get("id"),
        "title": award.get("display_name"),
        "funder": funder.get("display_name"),
        "funder_id": funder.get("id"),
        "funder_award_id": award.get("funder_award_id"),
        "year": award.get("start_year"),
        "amount_usd": finite_number(award.get("amount_usd")),
        "amount_usd_basis": award.get("amount_usd_basis"),
        "country": country,
        "country_basis": basis,
        "topic": topic.get("display_name"),
        "field": as_dict(topic.get("field")).get("display_name"),
        "domain": as_dict(topic.get("domain")).get("display_name"),
        "provenance": award.get("provenance"),
        "scope": scope.get("is_research"),
        "linked_outputs": finite_number(award.get("funded_outputs_count")),
        "child_award": child_award,
        "source_url": award.get("landing_page_url") or award.get("doi") or award.get("id"),
    }

def get_page(params, key):
    """Fetch one API page; retry temporary server/rate-limit errors safely."""
    if key:
        params = dict(params, api_key=key)
    request = urllib.request.Request(ENDPOINT + "?" + urllib.parse.urlencode(params), headers={"Accept":"application/json","User-Agent":"FundingLandscapePilot/0.1"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=35) as response:
                payload = json.load(response)
            if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
                raise RuntimeError("Unexpected API response format.")
            return payload
        except urllib.error.HTTPError as err:
            if err.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise RuntimeError(f"OpenAlex returned HTTP {err.code}. Check key, query and usage limits.") from None
            retry = err.headers.get("Retry-After","")
            # Do not hammer an exhausted budget; fail after bounded backoff.
            time.sleep(min(30, int(retry)) if retry.isdigit() else 2 ** attempt)
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt == 3:
                raise RuntimeError("Could not reach OpenAlex. Check internet access and retry.") from None
            time.sleep(2 ** attempt)

def fetch_awards(search, filters, limit, key):
    """Cursor-pagination; one unique row per OpenAlex award ID."""
    records, seen = [], set()
    cursor, previous = "*", None
    reported_count = None
    retrieved = 0
    while len(records) < limit and cursor and cursor != previous:
        params = {"per_page": min(100, limit - len(records)), "cursor": cursor}
        if search:
            params["search"] = search
        if filters:
            params["filter"] = filters
        page = get_page(params, key)
        meta = as_dict(page.get("meta"))
        if reported_count is None:
            reported_count = meta.get("count")
        results = page["results"]
        if not results:
            break
        for award in results:
            retrieved += 1
            if not isinstance(award, dict):
                continue
            row = normalize_award(award)
            if row["id"] and row["id"] not in seen:
                seen.add(row["id"])
                records.append(row)
            if len(records) >= limit:
                break
        print(f"Retrieved {len(records)} unique awards...", flush=True)
        previous, cursor = cursor, meta.get("next_cursor")
        if not key:
            break # Documentation: free API key required after first cursor page.
        time.sleep(0.15)
    return records, reported_count, retrieved

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", default="maternal health", help="OpenAlex search text (exploratory, not a validated health taxonomy)")
    parser.add_argument("--filter", default="", help="Optional documented OpenAlex filter expression")
    parser.add_argument("--limit", type=int, default=100, help="Maximum unique awards (1–10000)")
    parser.add_argument("--output", default="data/openalex_pilot.json")
    args = parser.parse_args()
    if not 1 <= args.limit <= 10000:
        parser.error("--limit must be between 1 and 10000.")
    key = os.environ.get("OPENALEX_API_KEY")
    if args.limit > 100 and not key:
        parser.error("Set your free OPENALEX_API_KEY environment variable for more than 100 records.")
    try:
        rows, count, retrieved = fetch_awards(args.search,args.filter,args.limit,key)
    except RuntimeError as err:
        parser.exit(1, f"Error: {err}\nNo new dataset was saved.\n")
    if not rows:
        parser.exit(1, "No awards retrieved. No new file saved. Try a broader query.\n")
    output = {
        "schema_version": "1.0",
        "dataset_type": "openalex_api_pilot",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source": ENDPOINT,
        "query": {"search":args.search,"filter":args.filter,"limit":args.limit,"reported_count":count},
        "notes":"Bounded API retrieval in returned order; not a probability sample and not a global funding estimate. Missing values retained. Amounts are recorded nominal USD, not disbursements or inflation-adjusted. Recipient geography may use institution location as proxy.",
        "raw_records_retrieved": retrieved,
        "records": rows
    }
    path=Path(args.output)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding="utf-8")
    print(f"Saved {len(rows)} unique award records to {path}. Open index.html and import this JSON file.")

if __name__ == "__main__":
    main()
