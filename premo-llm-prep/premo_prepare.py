#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
premo_prepare.py - Prepare the PreMo dataset (preterm-infant vital signs +
REDCap clinical data) for LLM fine-tuning.

Source dataset: PreMo, University of Virginia Dataverse
  doi:10.18130/V3/KCBTMS  (license ODC-By 1.0 + terms of use:
  confidentiality, statistical/research use, no re-identification)

What it does
------------
1. Finds the REDCap tables (redcap.*.parquet) and the per-patient vital-sign
   files (<subject_number>.parquet) anywhere under --input (recursive).
2. Joins the 4 REDCap tables per patient (subject_number_deid).
3. Summarizes each patient's vital-sign time series (HR / SpO2) into compact
   numeric features (no raw waveforms in the output).
4. Writes:
     cases.jsonl        one structured JSON per patient (features, ML-ready)
     instruct_train.jsonl / instruct_val.jsonl
                        Alpaca-style {instruction, input, output} pairs for
                        LLM fine-tuning (task templates below)
     prep_report.json   counts, skipped files, per-file errors
5. Every record carries the required attribution line.

Works locally (Windows/Mac/Linux) and in Google Colab (mount Drive first;
see the guide that ships with this script).

Usage
-----
  python premo_prepare.py --input /path/to/PreMo --out /path/to/out
  python premo_prepare.py --input D:\\premo\\PreMo --out D:\\premo\\out --max-patients 200
"""

import argparse
import json
import math
import os
import random
import sys
import traceback

import pandas as pd

ATTRIBUTION = ("Source: PreMo dataset, UVA Dataverse, doi:10.18130/V3/KCBTMS, "
               "ODC-By 1.0. De-identified data; statistical/research use only; "
               "no re-identification attempts.")

REDCAP_FILES = {
    "demographics": "redcap.Demographic and Perinatal data.parquet",
    "discharge": "redcap.Discharge & Outcomes data.parquet",
    "intubation": "redcap.Intubation eval data.parquet",
    "sepsis": "redcap.Sepsis or NEC eval data.parquet",
    "metadata": "redcap.metadata.parquet",
}

# REDCap helper columns that add no signal to text/features.
DROP_COLS = {"redcap_event_name", "redcap_repeat_instance"}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def clean(v):
    """Convert pandas/numpy values to plain JSON-safe Python values."""
    if v is None:
        return None
    try:
        if pd.isna(v):
            return None
    except (TypeError, ValueError):
        pass
    if hasattr(v, "item"):          # numpy scalar
        v = v.item()
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    import datetime as _dt
    if isinstance(v, (pd.Timestamp, _dt.datetime, _dt.date, _dt.time)):
        return v.isoformat()
    if isinstance(v, pd.Timedelta):
        return str(v)
    return v


def row_to_dict(row, labels=None):
    out = {}
    for k, v in row.items():
        if k in DROP_COLS:
            continue
        val = clean(v)
        if val is None or val == "" or val == "None":
            continue
        out[k] = val
    return out


def pct(mask, valid):
    """Percentage of True in mask over valid (non-NaN) entries."""
    if valid == 0:
        return None
    return round(100.0 * mask / valid, 2)


# --------------------------------------------------------------------------
# 1. locate files
# --------------------------------------------------------------------------
def find_files(input_dir):
    redcap, vitals = {}, []
    for root, _dirs, files in os.walk(input_dir):
        for fn in files:
            if not fn.lower().endswith(".parquet"):
                continue
            path = os.path.join(root, fn)
            lower = fn.lower()
            if lower.startswith("redcap."):
                for key, canon in REDCAP_FILES.items():
                    if lower == canon.lower():
                        redcap[key] = path
            else:
                stem = os.path.splitext(fn)[0]
                if stem.isdigit():
                    vitals.append(path)
    vitals.sort()
    return redcap, vitals


# --------------------------------------------------------------------------
# 2. REDCap tables -> per-patient dicts
# --------------------------------------------------------------------------
def load_redcap(redcap_paths, report):
    labels = {}
    if "metadata" in redcap_paths:
        try:
            m = pd.read_parquet(redcap_paths["metadata"])
            labels = dict(zip(m["field_name"], m["field_label"]))
        except Exception as e:
            report["errors"].append(f"metadata unreadable: {e}")

    single = {}   # subject -> merged one-row tables
    events = {}   # subject -> {form: [rows]}

    def merge(subject, form, d):
        rec = single.setdefault(subject, {})
        rec[form] = d

    for key in ("demographics", "discharge"):
        if key not in redcap_paths:
            report["errors"].append(f"missing REDCap table: {key}")
            continue
        df = pd.read_parquet(redcap_paths[key])
        for _, row in df.iterrows():
            sid = clean(row.get("subject_number_deid"))
            if sid is None:
                continue
            merge(sid, key, row_to_dict(row, labels))

    for key in ("intubation", "sepsis"):
        if key not in redcap_paths:
            report["errors"].append(f"missing REDCap table: {key}")
            continue
        df = pd.read_parquet(redcap_paths[key])
        for _, row in df.iterrows():
            sid = clean(row.get("subject_number_deid"))
            if sid is None:
                continue
            d = row_to_dict(row, labels)
            d.pop("subject_number_deid", None)
            if not d:
                continue
            events.setdefault(sid, {}).setdefault(key, []).append(d)

    return single, events, labels


# --------------------------------------------------------------------------
# 3. vital-sign summary per patient
# --------------------------------------------------------------------------
def summarize_vitals(path):
    df = pd.read_parquet(path)
    if df.empty:
        return None
    out = {}
    age = pd.to_numeric(df.get("age_us"), errors="coerce")
    if age.notna().sum() > 1:
        span_h = (age.max() - age.min()) / 3.6e9
        out["monitoring_hours"] = round(float(span_h), 1)
        out["age_start_days"] = round(float(age.min()) / 3.6e9 / 24, 1)
        out["age_end_days"] = round(float(age.max()) / 3.6e9 / 24, 1)
    out["n_samples"] = int(len(df))

    hr = pd.to_numeric(df.get("HR"), errors="coerce")
    spo2 = pd.to_numeric(df.get("SPO2"), errors="coerce")

    def stats(s, prefix):
        v = s.dropna()
        if v.empty:
            return
        out[f"{prefix}_mean"] = round(float(v.mean()), 1)
        out[f"{prefix}_std"] = round(float(v.std()), 1)
        out[f"{prefix}_min"] = round(float(v.min()), 1)
        out[f"{prefix}_p05"] = round(float(v.quantile(0.05)), 1)
        out[f"{prefix}_p95"] = round(float(v.quantile(0.95)), 1)
        out[f"{prefix}_max"] = round(float(v.max()), 1)
        out[f"{prefix}_pct_missing"] = round(100.0 * s.isna().mean(), 1)

    stats(hr, "hr")
    stats(spo2, "spo2")

    hv = hr.dropna()
    sv = spo2.dropna()
    if not hv.empty:
        out["hr_pct_below_100"] = pct((hv < 100).sum(), len(hv))
        out["hr_pct_above_180"] = pct((hv > 180).sum(), len(hv))
    if not sv.empty:
        out["spo2_pct_below_80"] = pct((sv < 80).sum(), len(sv))
        out["spo2_pct_below_85"] = pct((sv < 85).sum(), len(sv))
        out["spo2_pct_below_90"] = pct((sv < 90).sum(), len(sv))

    # desaturation events: contiguous SpO2 < 80 lasting >= 30 seconds
    try:
        mask = (spo2 < 80)
        grp = (mask != mask.shift()).cumsum()
        runs = pd.DataFrame({"mask": mask, "age": age, "grp": grp}).dropna(subset=["age"])
        events = 0
        for _, g in runs[runs["mask"]].groupby("grp"):
            if len(g) >= 2 and (g["age"].iloc[-1] - g["age"].iloc[0]) >= 30e6:
                events += 1
        out["desat_events_ge30s"] = int(events)
    except Exception:
        pass

    return out


# --------------------------------------------------------------------------
# 4. text rendering + instruction templates
# --------------------------------------------------------------------------
def yesno(v):
    if isinstance(v, str):
        return v.strip().lower() in ("yes", "y", "1", "true")
    if isinstance(v, (int, float)):
        return v == 1
    return False


def narrative_summary(case):
    """Human-readable English case summary (template, no PHI)."""
    d = case.get("clinical", {}).get("demographics", {})
    o = case.get("clinical", {}).get("discharge", {})
    vs = case.get("vitals_summary", {})
    parts = [f"De-identified preterm infant (case {case['subject_number_deid']})."]
    ga_w, ga_d = d.get("demograph_birth_ga_weeks"), d.get("demograph_birth_ga_days")
    if ga_w:
        ga = f"{int(ga_w)} weeks"
        if ga_d and not pd.isna(ga_d):
            ga += f" {int(ga_d)} days"
        parts.append(f"Gestational age at birth: {ga}.")
    if d.get("delivery_birth_weight"):
        parts.append(f"Birth weight: {int(d['delivery_birth_weight'])} g.")
    if d.get("demograph_gender"):
        parts.append(f"Sex: {d['demograph_gender']}.")
    if d.get("delivery_apgar_1_min") is not None:
        parts.append(f"Apgar 1/5 min: {clean(d.get('delivery_apgar_1_min'))}/"
                     f"{clean(d.get('delivery_apgar_5_min'))}.")
    sev = case.get("events", {}).get("sepsis", [])
    pos = [e for e in sev if yesno(e.get("culture_yn")) ]
    parts.append(f"Sepsis/NEC evaluations recorded: {len(sev)}"
                 + (f", {len(pos)} with cultures taken." if sev else "."))
    ints = case.get("events", {}).get("intubation", [])
    n_int = sum(1 for e in ints if yesno(e.get("intubation_yn")))
    parts.append(f"Intubation evaluations: {len(ints)}, intubated in {n_int}.")
    if vs:
        parts.append(
            "Vital-sign monitoring: {h} h, mean HR {hr} bpm, mean SpO2 {sp}%, "
            "{d8}% of time SpO2<80, {de} desaturation events >=30 s.".format(
                h=vs.get("monitoring_hours"), hr=vs.get("hr_mean"),
                sp=vs.get("spo2_mean"), d8=vs.get("spo2_pct_below_80"),
                de=vs.get("desat_events_ge30s")))
    if o:
        if yesno(o.get("died_yn")):
            parts.append("Outcome: died before discharge.")
        elif o.get("disch_dispo"):
            parts.append(f"Outcome: discharged ({o['disch_dispo']}).")
        if o.get("ivh_grade") is not None and not pd.isna(o.get("ivh_grade")):
            parts.append(f"IVH grade: {int(o['ivh_grade'])}.")
        if o.get("bpd_36_weeks"):
            parts.append(f"BPD at 36 weeks: {o['bpd_36_weeks']}.")
    return " ".join(parts)


def profile_input_text(case):
    """Compact input text for prediction/QA tasks (no outcome fields)."""
    d = case.get("clinical", {}).get("demographics", {})
    vs = case.get("vitals_summary", {})
    lines = [f"Case {case['subject_number_deid']} (de-identified preterm infant):"]
    for k, label in [
        ("demograph_birth_ga_weeks", "GA weeks at birth"),
        ("demograph_birth_ga_days", "GA days"),
        ("demograph_gender", "Sex"),
        ("delivery_birth_weight", "Birth weight (g)"),
        ("delivery_apgar_1_min", "Apgar 1 min"),
        ("delivery_apgar_5_min", "Apgar 5 min"),
        ("multiples", "Multiple birth"),
        ("pprom", "PPROM"),
        ("delivery_mode", "Delivery mode"),
    ]:
        v = clean(d.get(k))
        if v is not None:
            lines.append(f"- {label}: {v}")
    if vs:
        for k, label in [
            ("monitoring_hours", "Monitoring hours"),
            ("hr_mean", "HR mean (bpm)"), ("hr_std", "HR std"),
            ("hr_pct_below_100", "% time HR<100"),
            ("hr_pct_above_180", "% time HR>180"),
            ("spo2_mean", "SpO2 mean (%)"), ("spo2_std", "SpO2 std"),
            ("spo2_pct_below_80", "% time SpO2<80"),
            ("spo2_pct_below_90", "% time SpO2<90"),
            ("desat_events_ge30s", "Desaturation events >=30 s"),
        ]:
            if vs.get(k) is not None:
                lines.append(f"- {label}: {vs[k]}")
    return "\n".join(lines)


def build_instructions(case):
    """Alpaca-style (instruction, input, output) triples for one case."""
    items = []
    profile = profile_input_text(case)
    summary = narrative_summary(case)
    o = case.get("clinical", {}).get("discharge", {})

    # task 1: summarize the case
    items.append({
        "instruction": "Summarize this de-identified neonatal case in plain clinical language.",
        "input": profile,
        "output": summary,
    })

    # task 2: outcome questions (only when the outcome is recorded)
    if o:
        if o.get("died_yn") is not None:
            died = yesno(o.get("died_yn"))
            ans = "Yes, the infant died before discharge." if died else \
                f"No, the infant survived and was discharged ({clean(o.get('disch_dispo')) or 'disposition recorded'})."
            items.append({
                "instruction": "Based on this case profile, did the infant survive to discharge? Answer from the recorded outcome.",
                "input": profile,
                "output": ans,
            })
        if o.get("bpd_36_weeks"):
            items.append({
                "instruction": "According to the record, did this infant have bronchopulmonary dysplasia (BPD) at 36 weeks?",
                "input": profile,
                "output": f"Recorded BPD status at 36 weeks: {o['bpd_36_weeks']}.",
            })
        if o.get("ivh_grade") is not None and not pd.isna(o.get("ivh_grade")):
            items.append({
                "instruction": "What was this infant's recorded intraventricular hemorrhage (IVH) grade?",
                "input": profile,
                "output": f"The recorded IVH grade was {int(o['ivh_grade'])}.",
            })

    # task 3: vitals interpretation (descriptive, from computed stats only)
    vs = case.get("vitals_summary", {})
    if vs.get("spo2_pct_below_80") is not None and vs.get("hr_mean") is not None:
        level = ("frequent" if vs["spo2_pct_below_80"] > 5 else
                 "occasional" if vs["spo2_pct_below_80"] > 1 else "rare")
        items.append({
            "instruction": "Describe this infant's vital-sign stability from the monitoring summary.",
            "input": profile,
            "output": (f"Over {vs.get('monitoring_hours')} h of monitoring the mean heart rate was "
                       f"{vs.get('hr_mean')} bpm and mean SpO2 {vs.get('spo2_mean')}%. "
                       f"Desaturations below 80% were {level} "
                       f"({vs.get('spo2_pct_below_80')}% of the time, "
                       f"{vs.get('desat_events_ge30s')} events lasting at least 30 s)."),
        })
    return items


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Prepare PreMo parquet files for LLM fine-tuning.")
    ap.add_argument("--input", required=True, help="Folder containing the PreMo files (searched recursively).")
    ap.add_argument("--out", required=True, help="Output folder for jsonl files.")
    ap.add_argument("--max-patients", type=int, default=0, help="Process at most N vitals files (0 = all).")
    ap.add_argument("--val-fraction", type=float, default=0.05, help="Validation split fraction (default 0.05).")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    report = {"input": args.input, "attribution": ATTRIBUTION,
              "vitals_found": 0, "vitals_processed": 0, "patients_with_clinical": 0,
              "instruction_examples": 0, "skipped": [], "errors": []}

    redcap_paths, vitals = find_files(args.input)
    report["redcap_tables"] = sorted(redcap_paths.keys())
    report["vitals_found"] = len(vitals)
    print(f"Found {len(vitals)} vitals files, REDCap tables: {sorted(redcap_paths)}")

    if not vitals:
        print("No vitals parquet files found. Check --input.", file=sys.stderr)
        sys.exit(1)

    single, events, _labels = load_redcap(redcap_paths, report)

    if args.max_patients:
        vitals = vitals[: args.max_patients]

    cases_path = os.path.join(args.out, "cases.jsonl")
    n = 0
    with open(cases_path, "w", encoding="utf-8") as fc:
        for i, path in enumerate(vitals, 1):
            sid = os.path.splitext(os.path.basename(path))[0]
            try:
                vs = summarize_vitals(path)
            except Exception as e:
                report["skipped"].append({"file": path, "error": str(e)})
                continue
            if vs is None:
                report["skipped"].append({"file": path, "error": "empty file"})
                continue
            try:
                sid_key = int(sid)
            except ValueError:
                sid_key = sid
            case = {
                "subject_number_deid": sid_key,
                "clinical": single.get(sid_key, {}),
                "events": events.get(sid_key, {}),
                "vitals_summary": vs,
                "attribution": ATTRIBUTION,
            }
            if case["clinical"]:
                report["patients_with_clinical"] += 1
            fc.write(json.dumps(case, ensure_ascii=False) + "\n")
            n += 1
            if i % 100 == 0:
                print(f"  processed {i}/{len(vitals)} vitals files")
    report["vitals_processed"] = n

    # ---- instruction dataset
    cases = []
    with open(cases_path, encoding="utf-8") as fc:
        for line in fc:
            cases.append(json.loads(line))
    rng = random.Random(args.seed)
    rng.shuffle(cases)
    n_val = max(1, int(len(cases) * args.val_fraction)) if cases else 0
    val_cases, train_cases = cases[:n_val], cases[n_val:]

    def write_instruct(subset, name):
        count = 0
        with open(os.path.join(args.out, name), "w", encoding="utf-8") as f:
            for case in subset:
                for ex in build_instructions(case):
                    ex["attribution"] = ATTRIBUTION
                    f.write(json.dumps(ex, ensure_ascii=False) + "\n")
                    count += 1
        return count

    n_train = write_instruct(train_cases, "instruct_train.jsonl")
    n_val = write_instruct(val_cases, "instruct_val.jsonl")
    report["instruction_examples"] = {"train": n_train, "val": n_val}

    with open(os.path.join(args.out, "prep_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, default=str)

    print(json.dumps({k: report[k] for k in
                      ("vitals_found", "vitals_processed", "patients_with_clinical",
                       "instruction_examples")}, indent=2))
    print(f"Done. Outputs in: {args.out}")


if __name__ == "__main__":
    main()
