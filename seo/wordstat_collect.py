#!/usr/bin/env python3
"""
Phase 2.5 / Step 2 — Collect monthly frequencies from Yandex Wordstat
via the Yandex Direct API (v4 Live JSON). Fills `frequency` in seed_keywords.json.

Requires an OAuth token:  export YANDEX_DIRECT_TOKEN=...
(GeoID 213 = Москва. Override with --geo.)

Flow per Yandex docs: CreateNewWordstatReport -> poll GetWordstatReportList
-> GetWordstatReport -> DeleteWordstatReport. Batches <=10 phrases/report,
keeps <=5 reports in queue, polls until 'Done'. Re-run is safe: skips phrases
that already have a frequency.

Usage:
  export YANDEX_DIRECT_TOKEN=...
  python3 seo/wordstat_collect.py            # all phrases
  python3 seo/wordstat_collect.py --limit 500
"""
import json, os, sys, time, argparse, urllib.request

API = "https://api.direct.yandex.ru/live/v4/json/"
HERE = os.path.dirname(__file__)
SEED = os.path.join(HERE, "seed_keywords.json")

def call(token, method, param):
    body = json.dumps({"method": method, "token": token, "param": param}).encode("utf-8")
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.loads(r.read().decode("utf-8"))
    if "error_code" in data:
        raise RuntimeError(f"{method}: {data.get('error_code')} {data.get('error_str')} {data.get('error_detail','')}")
    return data.get("data")

def chunk(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i+n]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--geo", type=int, default=213, help="Yandex GeoID (213=Москва)")
    ap.add_argument("--limit", type=int, default=0, help="cap phrases this run (0=all)")
    args = ap.parse_args()

    token = os.environ.get("YANDEX_DIRECT_TOKEN")
    if not token:
        sys.exit("Set YANDEX_DIRECT_TOKEN (Yandex Direct OAuth token).")

    rows = json.load(open(SEED, encoding="utf-8"))
    by_phrase = {r["phrase"]: r for r in rows}
    pending = [r["phrase"] for r in rows if r.get("frequency") is None]
    if args.limit:
        pending = pending[:args.limit]
    print(f"phrases pending: {len(pending)}")

    batches = list(chunk(pending, 10))
    queue = []   # (report_id, [phrases])
    done = 0

    def drain():
        nonlocal done
        statuses = call(token, "GetWordstatReportList", {}) or []
        ready = {s["ReportID"]: s for s in statuses if s.get("StatusReport") == "Done"}
        still = []
        for rid, phrases in queue:
            if rid in ready:
                rep = call(token, "GetWordstatReport", rid) or []
                # rep: list of {Phrase, SearchedWith:[{Phrase,Shows}]}; top-level Phrase is the seed
                for item in rep:
                    ph = (item.get("Phrase") or "").strip().lower()
                    shows = None
                    for sw in item.get("SearchedWith", []) or []:
                        if (sw.get("Phrase") or "").strip().lower() == ph:
                            shows = sw.get("Shows"); break
                    if shows is None and item.get("SearchedWith"):
                        shows = item["SearchedWith"][0].get("Shows")
                    if ph in by_phrase:
                        by_phrase[ph]["frequency"] = int(shows or 0)
                call(token, "DeleteWordstatReport", rid)
                done += len(phrases)
            else:
                still.append((rid, phrases))
        queue[:] = still

    for b in batches:
        # keep at most 5 reports queued
        while len(queue) >= 5:
            drain()
            if len(queue) >= 5:
                time.sleep(10)
        rid = call(token, "CreateNewWordstatReport", {"Phrases": b, "GeoID": [args.geo]})
        queue.append((rid, b))
        print(f"queued report {rid} ({len(b)} phrases); collected {done}")

    while queue:
        drain()
        if queue:
            time.sleep(10)

    json.dump(rows, open(SEED, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    have = sum(1 for r in rows if r.get("frequency") is not None)
    print(f"done. frequencies filled: {have}/{len(rows)}")

if __name__ == "__main__":
    main()
