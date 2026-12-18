#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_premo.py - download PreMo files from the UVA Dataverse to YOUR machine.

The repository does not contain the full dataset. This script fetches the REDCap tables and a
number of per-patient vital-sign files through the public Dataverse API, so you can run
premo_prepare.py on real data locally.

Dataset (cite it as the dataset page asks):
  German Mesner, Ian, 2026, "PreMo: A Clinical and Vital Sign Dataset of Very-Low-Birth Weight
  Infants from 4 Neonatal Intensive Care Units", https://doi.org/10.18130/V3/KCBTMS,
  University of Virginia Dataverse, V1
Licence: the dataset page / LICENSE.txt: Open Data Commons Attribution License (ODC-By) v1.0.
  The dataset's own metadata (ro-crate-metadata.json) states CC BY-NC-SA 4.0 and
  "University of Virginia Board of Visitors 2026". See LICENSES.md in this repository.
Terms of use: confidentiality; no re-identification of research subjects; report any
  inadvertent identification to the dataset's point of contact.

Usage:
  python3 fetch_premo.py --out premo_data --patients 9
  python3 fetch_premo.py --out premo_data --ids 1002700 1008600
  python3 fetch_premo.py --out premo_data --all     # about 11 GB, 3,800+ files
Standard library only.
"""
import argparse, json, os, sys, urllib.parse, urllib.request

BASE = "https://dataverse.lib.virginia.edu"
DOI = "doi:10.18130/V3/KCBTMS"
REDCAP = [
    "redcap.Demographic and Perinatal data.parquet",
    "redcap.Discharge & Outcomes data.parquet",
    "redcap.Intubation eval data.parquet",
    "redcap.Sepsis or NEC eval data.parquet",
    "redcap.metadata.parquet",
    "LICENSE.txt",
]
CITATION = ('German Mesner, Ian, 2026, "PreMo: A Clinical and Vital Sign Dataset of Very-Low-Birth '
            'Weight Infants from 4 Neonatal Intensive Care Units", https://doi.org/10.18130/V3/KCBTMS, '
            'University of Virginia Dataverse, V1')


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "premo-fetch/1.0"})
    return urllib.request.urlopen(req, timeout=120)


def main():
    ap = argparse.ArgumentParser(description="Download PreMo files from the UVA Dataverse.")
    ap.add_argument("--out", default="premo_data")
    ap.add_argument("--patients", type=int, default=9, help="how many patient vital-sign files (first N by subject number, skipping near-empty files)")
    ap.add_argument("--ids", nargs="*", help="specific subject numbers")
    ap.add_argument("--all", action="store_true", help="every patient file (about 11 GB)")
    a = ap.parse_args()
    meta = json.load(get(f"{BASE}/api/datasets/:persistentId/?persistentId={urllib.parse.quote(DOI)}"))
    files = {f["dataFile"]["filename"]: f["dataFile"] for f in meta["data"]["latestVersion"]["files"]}
    pats = {n[:-8]: d for n, d in files.items() if n.endswith(".parquet") and n[:-8].isdigit()}
    if a.all:
        ids = sorted(pats)
    elif a.ids:
        ids = [i for i in a.ids if i in pats]
        if len(ids) != len(a.ids):
            sys.exit("Unknown subject number(s): " + ", ".join(i for i in a.ids if i not in pats))
    else:
        ids = [i for i in sorted(pats) if pats[i]["filesize"] > 500_000][: a.patients]
    wanted = [n for n in REDCAP if n in files] + [i + ".parquet" for i in ids]
    os.makedirs(a.out, exist_ok=True)
    total = sum(files[n]["filesize"] for n in wanted)
    print(f"Downloading {len(wanted)} files ({total/1e6:.1f} MB) to {a.out}")
    for n in wanted:
        dest = os.path.join(a.out, n)
        if os.path.exists(dest) and os.path.getsize(dest) == files[n]["filesize"]:
            continue
        with get(f"{BASE}/api/access/datafile/{files[n]['id']}") as r, open(dest, "wb") as w:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                w.write(b)
        print("  ", n)
    print("\nCite as:\n" + CITATION)
    print("\nNext: python3 premo_prepare.py --input", a.out, "--out out/")


if __name__ == "__main__":
    main()
