#!/usr/bin/env python3
"""Build the first cut of the RWA dataset from the DefiLlama /protocols snapshot.

python3 build_rwa.py
Inputs : data/llama_protocols_snapshot.json  (https://api.llama.fi/protocols)
Outputs: data/rwa_candidates.csv (top 40 RWA protocols by DefiLlama TVL, flags included)

Every figure here is the aggregator's TVL, dated by the snapshot time in data/meta.json.
It is a CANDIDATE table: "tvl" is the aggregator's number, not an issuer-reported AUM.
"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, "data", "llama_protocols_snapshot.json")

# Projects whose DefiLlama TVL may overlap with another row (wrapper funds, parent labels).
OVERLAP_NOTES = {
    "ethena-usdtb": "wrapper of a tokenized treasury fund (holder of BlackRock BUIDL / similar); do not add to the fund's own AUM",
    "sky-rwa": "label for Sky's RWA exposure; may overlap with the underlying funds (e.g. BUIDL, Centrifuge)",
    "usual-usd0": "stablecoin backed by RWA; its TVL may include the underlying collateral",
    "frax-usd": "stablecoin backed by RWA collateral; may overlap with the collateral rows",
    "usd-ai": "stablecoin backed by RWA/private credit; may overlap with underlying credit rows",
    "stusdt": "wrapper over staked USDT/RWA strategies; check against the parent",
}


def main():
    with open(RAW, encoding="utf-8") as fh:
        data = json.load(fh)
    rwa = [p for p in data if p.get("category") == "RWA"]
    rwa.sort(key=lambda p: -(p.get("tvl") or 0))

    out = os.path.join(ROOT, "data", "rwa_candidates.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["rank", "project", "slug", "chains", "tvl_usd_defillama", "issuer_site",
                    "twitter", "description", "overlap_flag", "llama_url"])
        for i, p in enumerate(rwa[:40], 1):
            w.writerow([
                i,
                p.get("name") or "",
                p.get("slug") or "",
                "; ".join(p.get("chains") or []),
                f"{p.get('tvl') or 0:,.0f}",
                p.get("url") or "",
                p.get("twitter") or "",
                (p.get("description") or "").replace("\n", " ")[:200],
                OVERLAP_NOTES.get(p.get("slug") or "", ""),
                f"https://defillama.com/protocol/{p.get('slug')}",
            ])
    print(json.dumps({"rwa_total": len(rwa), "written": 40, "out": out}))


if __name__ == "__main__":
    main()
