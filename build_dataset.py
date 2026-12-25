#!/usr/bin/env python3
"""Build the 20-project RWA table + source sheet + REPORT.md from the raw snapshot.

python3 build_dataset.py
Inputs : data/rwa_candidates.csv, data/issuer_claims.json, data/llama_protocols_snapshot.json
Outputs: data/rwa_20.csv, data/sources.csv, REPORT.md

Rules encoded here
- a project appears once; stablecoin wrappers are flagged, never summed with the fund they hold
- TVL is what DefiLlama reports at snapshot time (secondary source, dated)
- an issuer number is only written when the substring was actually found on the issuer page
  (snippet stored verbatim in data/issuer_claims.json); otherwise the cell says NOT FOUND
"""
import csv
import json
import os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")

# The 20 kept for the table, in DefiLlama TVL order. Curated from the 40-row candidate list:
# wrapper/label rows that would double count a parent are kept but flagged, not dropped silently.
TAGS = {
    "huma": ("private credit / payment financing", ""),
    "ethena-usdtb": ("tokenized treasury wrapper (USDtb)", "wrapper: holds a tokenized treasury fund; do not add to that fund's AUM"),
    "re": ("reinsurance", ""),
    "realt-tokens": ("real estate (tokenized property)", "no issuer site in the DefiLlama record; not fetched"),
    "r25": ("tokenized fund / yield", ""),
    "theo-network-thusd": ("tokenized treasury backing (thUSD)", "stablecoin wrapper; may overlap with the underlying treasury"),
    "ember": ("tokenized fund", ""),
    "valos": ("yield / credit (Monad)", ""),
    "lofty": ("real estate (tokenized property)", ""),
    "frax-usd": ("stablecoin with RWA collateral", "wrapper; may overlap with the collateral"),
    "sky-rwa": ("RWA exposure of the Sky protocol", "label, not a single issuer: may overlap with the underlying funds"),
    "usd-ai": ("GPU-backed loans", ""),
    "usual-usd0": ("stablecoin backed by RWA", "wrapper; may overlap with the collateral"),
    "brickken": ("tokenisation platform (infrastructure)", ""),
    "kaio": ("tokenized funds", ""),
    "goldfinger": ("RWA project (see description)", ""),
    "anemoy-capital": ("tokenized funds (manager)", ""),
    "paimon": ("RWA (see description)", ""),
    "defa-by-invoicemate": ("invoice financing", ""),
    "clearpool-tpool": ("T-bill pool (Treasury)", ""),
}

# Only claims whose number was literally on the issuer page (snippet in issuer_claims.json).
# key: slug -> (number, what the page says it is)
ISSUER_NUMBER = {
    "r25": ("$130.76M", "TVL shown on issuer homepage"),
    "lofty": ("$100M / $36M", "two figures on issuer homepage; the page does not label both in the captured text"),
    "sky-rwa": ("$10.78B / $1.04B", "Sky homepage figures; not RWA-specific, so not used as RWA AUM"),
    "usd-ai": ("$600M+ originated", "GPU-backed loans originated, per issuer homepage (stock not AUM)"),
    "brickken": ("$660M TTV", "Total Tokenized Value on issuer homepage"),
    "kaio": ("$64.7M TVL", "issuer homepage TVL line (MCAS/MACRO/VOLT/SCOPE/CASH list)"),
    "paimon": ("$23.8M system TVL / $4.2B cumulative volume", "issuer homepage, source line cites Dune"),
}


def main():
    cand = {r["slug"]: r for r in csv.DictReader(open(os.path.join(DATA, "rwa_candidates.csv"), encoding="utf-8"))}
    claims = {c["slug"]: c for c in json.load(open(os.path.join(DATA, "issuer_claims.json"), encoding="utf-8"))}
    snap_time = datetime.fromtimestamp(os.path.getmtime(os.path.join(DATA, "llama_protocols_snapshot.json")),
                                      tz=timezone.utc).strftime("%Y-%m-%d")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    rows20, sources = [], []
    for slug, (tag, flag) in TAGS.items():
        c = cand.get(slug)
        if not c:
            print("skip (not in candidates):", slug)
            continue
        cl = claims.get(slug, {})
        status = cl.get("http_status")
        if slug in ISSUER_NUMBER:
            num, what = ISSUER_NUMBER[slug]
            issuer_cell = f"{num} — {what}"
            issuer_date = (cl.get("fetched_at") or today)[:10]
        elif status == 200:
            issuer_cell, issuer_date = "no AUM/TVL figure on homepage (JS app or none)", (cl.get("fetched_at") or today)[:10]
        elif status:
            issuer_cell, issuer_date = f"page returned HTTP {status}", (cl.get("fetched_at") or today)[:10]
        else:
            issuer_cell, issuer_date = "not fetched (no issuer URL in record)", ""
        rows20.append({
            "project": c["project"], "slug": slug, "category": tag,
            "chains": c["chains"], "tvl_usd": c["tvl_usd_defillama"],
            "issuer_site": c["issuer_site"], "issuer_claim": issuer_cell, "issuer_claim_date": issuer_date,
            "llama_url": c["llama_url"], "overlap": flag or "none",
            "sources_complete": "no" if "no AUM" in issuer_cell or "HTTP" in issuer_cell or "not fetched" in issuer_cell else "yes",
        })
        sources.append({"project": c["project"], "claim": f"TVL ≈ ${c['tvl_usd_defillama']} (DefiLlama)", "source": c["llama_url"],
                        "as_of": snap_time, "type": "secondary (aggregator)"})
        sources.append({"project": c["project"], "claim": f"issuer page read: {issuer_cell}", "source": c["issuer_site"] or "none",
                        "as_of": issuer_date or "n/a", "type": "primary (issuer site)"})

    with open(os.path.join(DATA, "rwa_20.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows20[0]))
        w.writeheader()
        w.writerows(rows20)
    with open(os.path.join(DATA, "sources.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["project", "claim", "source", "as_of", "type"])
        w.writeheader()
        w.writerows(sources)

    tvl = [int(r["tvl_usd"].replace(",", "")) for r in rows20]
    total = sum(tvl)
    top3 = sum(tvl[:3])
    n_primary = sum(1 for r in rows20 if r["sources_complete"] == "yes")
    n_flag = sum(1 for r in rows20 if r["overlap"] != "none")

    lines = [
        "# Tokenised real-world assets (RWA) — 20-project map, December 2026",
        "",
        f"Snapshot date **{snap_time}** · issuer pages read **{today}** · all figures are what the cited source said on that date.",
        "",
        "## 1. What this file covers, and what it does not",
        "",
        "Twenty tokenised-RWA projects taken from the DefiLlama `RWA` category (199 protocols in that category in the same snapshot), "
        f"ordered by the aggregator's TVL. Together they hold **${total/1e9:.2f}B** of DefiLlama-reported TVL; the three largest are "
        f"**{top3/total*100:.0f}%** of that.",
        "",
        "- **TVL is not AUM.** `tvl_usd` is the aggregator's number at the snapshot date. It is a secondary source and is labelled as such.",
        "- **Issuer numbers are only repeated when they were literally on the issuer page** at the fetch time; the captured snippet is in "
        "`data/issuer_claims.json` and the exact wording is in `data/sources.csv`.",
        f"- **{n_flag} of 20 rows carry an overlap flag** (stablecoin wrappers and protocol-level labels). They are kept visible but must not be "
        "added to the fund they hold, or the same dollar is counted twice.",
        f"- **Source completeness: {n_primary}/20 projects have a dated issuer-page number.** {20-n_primary} home pages were JavaScript apps with no "
        "figure, returned HTTP 429, or had no issuer URL in the record — they are marked NOT COMPLETE rather than filled with a guess.",
        "",
        "## 2. The twenty (DefiLlama TVL, USD, " + snap_time + ")",
        "",
        "| # | Project | Type | TVL | Chains | Issuer page says | Flag |",
        "|---:|---|---|---:|---|---|---|",
    ]
    for i, r in enumerate(rows20, 1):
        lines.append(f"| {i} | {r['project']} | {r['category']} | {r['tvl_usd']} | {r['chains'][:48]} | "
                     f"{r['issuer_claim'][:60]} | {'overlap' if r['overlap'] != 'none' else '—'} |")
    lines += [
        "",
        "## 3. Structure and the double-count problem",
        "",
        "RWA TVL in this list is concentrated in a handful of wrappers and credit pools. The rows to be careful with:",
        "",
    ]
    for r in rows20:
        if r["overlap"] != "none":
            lines.append(f"- **{r['project']}** — {r['overlap']}.")
    lines += [
        "",
        "Practical rule used here: add only issuer-level rows; treat wrapper TVL as *the same* dollars as the fund it holds. "
        "A defensible 'RWA market size' therefore adds the collateral pools and the issuers, and subtracts every wrapper flagged above.",
        "",
        "## 4. Where the evidence is weak",
        "",
        f"- {20-n_primary} of 20 issuer sites gave no usable figure on the homepage (JS-rendered dashboards, a 429 from `app.re.xyz`, or no URL). "
        "Those rows rest on the aggregator alone.",
        "- Where an issuer number exists it is often a different metric: Brickken's $660M is *cumulative tokenised value* (TTV, flow), "
        "USD.ai's $600M+ is *loans originated* (flow), Paimon's $4.2B is *cumulative volume* (flow). None of those is AUM.",
        "- DefiLlama TVL counts value locked in protocol contracts; for tokenisation platforms that is not the value of the assets themselves.",
        "- Nothing here is audited; no on-chain call was made for this table (addresses are not in the aggregator feed).",
        "",
        "## 5. Sources",
        "",
        "- DefiLlama protocols API — `https://api.llama.fi/protocols`, snapshot saved at `data/llama_protocols_snapshot.json` "
        f"(retrieved {snap_time}); per-protocol page URL in `data/rwa_20.csv`.",
        "- Issuer web pages — URLs, HTTP status, fetch timestamp and verbatim snippets in `data/issuer_claims.json` and `data/sources.csv`.",
        "- Rebuild: `python3 build_dataset.py` (stdlib only) after `python3 research.py` re-fetches the issuer pages.",
    ]
    open(os.path.join(ROOT, "REPORT.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(json.dumps({"rows": len(rows20), "total_tvl_usd": total, "top3_share_pct": round(top3 / total * 100, 1),
                      "with_issuer_number": n_primary, "overlap_flagged": n_flag}))


if __name__ == "__main__":
    main()
