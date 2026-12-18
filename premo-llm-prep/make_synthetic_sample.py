#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write a small, fully synthetic input folder in the layout premo_prepare.py reads.

Every value is random (fixed seed). No row comes from the real PreMo dataset, and the
subject numbers (9000001 and up) are made up. Use it to try the pipeline without data:

    python3 make_synthetic_sample.py --out synthetic_input
    python3 premo_prepare.py --input synthetic_input --out synthetic_output
"""
import argparse, os, random
import numpy as np
import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="synthetic_input")
    ap.add_argument("--patients", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rnd = random.Random(7)
    rng = np.random.default_rng(7)
    ids = [9000001 + i for i in range(a.patients)]

    demo, disch, intub, seps = [], [], [], []
    for sid in ids:
        ga = rnd.randint(23, 32)
        demo.append({
            "subject_number_deid": sid, "demograph_birth_ga_weeks": float(ga),
            "demograph_birth_ga_days": float(rnd.randint(0, 6)),
            "demograph_gender": rnd.choice(["Female", "Male"]),
            "delivery_birth_weight": float(400 + (ga - 22) * 95 + rnd.randint(-80, 80)),
            "delivery_apgar_1_min": float(rnd.randint(1, 8)), "delivery_apgar_5_min": float(rnd.randint(3, 9)),
            "multiples": rnd.choice(["Yes", "No"]), "pprom": rnd.choice(["Yes", "No"]),
            "delivery_mode": rnd.choice(["C-section", "Vaginal Delivery"]),
        })
        disch.append({"subject_number_deid": sid, "died_yn": "No", "disch_dispo": rnd.choice(["Home", "Transferred"]),
                      "ivh_grade": float(rnd.randint(0, 2)), "bpd_36_weeks": rnd.choice(["Yes", "No"])})
        for _ in range(rnd.randint(0, 2)):
            intub.append({"subject_number_deid": sid, "intubation_yn": rnd.choice(["Yes", "No"])})
        for _ in range(rnd.randint(0, 2)):
            seps.append({"subject_number_deid": sid, "culture_yn": rnd.choice(["Yes", "No"])})
        n = 6 * 3600  # six hours at 1 sample per second
        t = np.arange(n) * 1_000_000 + rnd.randint(5, 30) * 86_400_000_000
        hr = np.clip(rng.normal(155, 12, n), 70, 220)
        sp = np.clip(rng.normal(95, 3, n), 60, 100)
        for _ in range(rnd.randint(1, 5)):  # a few synthetic desaturations
            s = rnd.randint(0, n - 120)
            sp[s:s + rnd.randint(35, 90)] = rng.uniform(65, 78)
        pd.DataFrame({"age_us": t, "HR": hr, "SPO2": sp}).to_parquet(os.path.join(a.out, f"{sid}.parquet"))

    def w(name, rows, cols):
        pd.DataFrame(rows, columns=cols).to_parquet(os.path.join(a.out, name))
    w("redcap.Demographic and Perinatal data.parquet", demo, list(demo[0]))
    w("redcap.Discharge & Outcomes data.parquet", disch, list(disch[0]))
    w("redcap.Intubation eval data.parquet", intub or [{"subject_number_deid": ids[0], "intubation_yn": "No"}], ["subject_number_deid", "intubation_yn"])
    w("redcap.Sepsis or NEC eval data.parquet", seps or [{"subject_number_deid": ids[0], "culture_yn": "No"}], ["subject_number_deid", "culture_yn"])
    w("redcap.metadata.parquet", [{"field_name": "demograph_gender", "field_label": "Sex"}], ["field_name", "field_label"])
    print(f"Wrote {len(ids)} synthetic patients to {a.out}")


if __name__ == "__main__":
    main()
