#!/usr/bin/env python3
"""Fetch the issuer sites of the RWA candidates and pull sentences that mention AUM/TVL.

python3 research.py [n]
Writes data/issuer_pages/<slug>.txt  (page text, truncated) and data/issuer_claims.json
Each claim: {slug, url, fetched_at, http_status, snippet}
This is evidence gathering for the source sheet: nothing is asserted without the snippet.
"""
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html import unescape

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
PAGES = os.path.join(DATA, "issuer_pages")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
KEYS = re.compile(r"(AUM|assets under management|assets under|billion|\bB\b|million|\bM\b|TVL|total value locked)", re.I)


def strip_html(html):
    html = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", html, flags=re.S | re.I)
    text = unescape(re.sub(r"<[^>]+>", "\n", html))
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n{2,}", "\n", text).strip()


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    os.makedirs(PAGES, exist_ok=True)
    rows = list(csv.DictReader(open(os.path.join(DATA, "rwa_candidates.csv"), encoding="utf-8")))[:n]
    out, done = [], set()
    for r in rows:
        url = r["issuer_site"].strip()
        slug = r["slug"]
        if not url or slug in done:
            continue
        done.add(slug)
        rec = {"slug": slug, "project": r["project"], "url": url,
               "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
            with urllib.request.urlopen(req, timeout=15) as fh:
                rec["http_status"] = fh.status
                rec["final_url"] = fh.geturl()
                body = fh.read(500_000).decode("utf-8", errors="replace")
            text = strip_html(body)
            open(os.path.join(PAGES, f"{slug}.txt"), "w", encoding="utf-8").write(text[:20000])
            rec["chars"] = len(text)
            rec["aum_dollar_mentions"] = [m.group(0) for m in re.finditer(r"\$\s?[\d.,]+\s?(?:[BMK]\b|billion|million)", text)][:8]
            snips = []
            for m in KEYS.finditer(text):
                s = text[max(0, m.start() - 90): m.end() + 90].replace("\n", " ")
                snips.append(re.sub(r"\s+", " ", s))
                if len(snips) >= 5:
                    break
            rec["snippets"] = snips
        except urllib.error.HTTPError as e:
            rec["http_status"] = e.code
            rec["error"] = f"HTTPError {e.code}"
        except Exception as e:  # noqa: BLE001
            rec["error"] = f"{type(e).__name__}: {str(e)[:120]}"
        out.append(rec)
        print(slug, rec.get("http_status"), rec.get("error", ""), (rec.get("aum_dollar_mentions") or [])[:2], flush=True)
        time.sleep(1.0)
    with open(os.path.join(DATA, "issuer_claims.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("fetched", len(out))


if __name__ == "__main__":
    main()
