<div dir="rtl">

# PreMo: تجهيز بيانات لتدريب نموذج

</div>

# PreMo data preparation

> **سكربت بايثون يحوّل بيانات PreMo لصيغة تعليمات جاهزة للتدريب.**
>
> A Python script that turns PreMo data into instruction data ready for training.

<div dir="rtl">

## عن المشروع

سكربت بايثون بيجهّز بيانات مجموعة PreMo ويحوّلها لصيغة تعليمات (instruct) تصلح لتدريب نموذج: ملفات تدريب وتحقق وتقرير جاهزية. موجّه لفريق المشروع ولأي حد بيجهّز بيانات تدريب طبية ويحتاج تقسيمًا منضبطًا وتقريرًا يوضّح ما تم.

</div>

## About

A Python script that prepares the PreMo dataset and converts it into instruction format for training: train and validation files plus a readiness report. For the project team and anyone preparing medical training data who needs a controlled split and a report of what was produced.


<div dir="rtl">

## لقطات من التطبيق

</div>

**Real data (de-identified PreMo records) / بيانات حقيقية (سجلات PreMo منزوعة الهوية):**

<table>
<tr><td align="center"><img src="docs/screenshots/04-real-run.png" width="440" alt="Fetch and prepare run on real PreMo records"><br><sub>حقيقي: تحميل وتجهيز ٩ مرضى · REAL: fetch and prepare, 9 patients</sub></td><td align="center"><img src="docs/screenshots/05-real-example.png" width="440" alt="A real derived training example"><br><sub>حقيقي: مثال تدريب مشتق من سجل حقيقي · REAL: a training example derived from a real record</sub></td></tr>
</table>

**Synthetic data (random values, not real records) / بيانات اصطناعية (قيم عشوائية، مش سجلات حقيقية):**

<table>
<tr><td align="center"><img src="docs/screenshots/02-synthetic-run.png" width="440" alt="Run on synthetic data"><br><sub>اصطناعي · SYNTHETIC: run</sub></td><td align="center"><img src="docs/screenshots/03-synthetic-example.png" width="440" alt="A synthetic training example"><br><sub>اصطناعي · SYNTHETIC: a training example</sub></td></tr>
<tr><td align="center"><img src="docs/screenshots/01-cli-help.png" width="440" alt="CLI help"><br><sub>مساعدة الأوامر · CLI help</sub></td><td></td></tr>
</table>

<div dir="rtl">

## المزايا

- تحويل بيانات PreMo لصيغة instruct
- تقسيم تدريب/تحقق بنسبة قابلة للضبط
- حد أقصى لعدد الملفات المعالجة
- بذرة ثابتة لتكرار النتيجة
- تقرير جاهزية بصيغة JSON
- مولّد بيانات تجريبية اصطناعية بالكامل لتجربة الخط بدون بيانات حقيقية

</div>

## Features

- Converts PreMo data into instruction format
- Configurable train/validation split
- A cap on how many files are processed
- Fixed seed for reproducible output
- A JSON readiness report
- A fully synthetic data generator, to try the pipeline without real data


<div dir="rtl">

## التشغيل

</div>

```bash
pip install pandas pyarrow
cd premo-llm-prep

# 1) try it with synthetic data (no download needed)
python3 make_synthetic_sample.py --out synthetic_input
python3 premo_prepare.py --input synthetic_input --out synthetic_sample_output

# 2) run it on real PreMo files, downloaded to your own machine
python3 fetch_premo.py --out premo_data --patients 9     # about 19 MB; --all is about 11 GB
python3 premo_prepare.py --input premo_data --out out/ --val-fraction 0.05
```

<div dir="rtl">

`fetch_premo.py` بينزّل ملفات PreMo من Dataverse جامعة فيرجينيا على جهازك، والاستشهاد المطلوب مكتوب في أول الملف.

</div>

`fetch_premo.py` downloads the PreMo files from the University of Virginia Dataverse to your machine. The required citation is in the header of the file.

<div dir="rtl">

## البيانات والترخيص والاستشهاد

</div>

## Data, attribution and licences

**Two kinds of sample data are in this repository. They are kept apart and labelled.**

| Folder | What it is |
|---|---|
| `premo-llm-prep/real_sample/` | **Real PreMo records, de-identified.** 9 infants, processed by `premo_prepare.py` into `cases_SAMPLE.jsonl`, `instruct_train_SAMPLE.jsonl`, `instruct_val_SAMPLE.jsonl` and `prep_report.json`. Taken from the PreMo dataset below. The dataset calls the data de-identified; this repository does not claim it is anonymous. |
| `premo-llm-prep/synthetic_sample_output/` | **Synthetic data, not real records.** Made by `make_synthetic_sample.py` (random values, fixed seed, subject numbers 9000001 and up). It exists so the pipeline runs without any download. |

**Dataset.** German Mesner, Ian, 2026, "PreMo: A Clinical and Vital Sign Dataset of Very-Low-Birth Weight Infants from 4 Neonatal Intensive Care Units", <https://doi.org/10.18130/V3/KCBTMS>, University of Virginia Dataverse, V1. Copyright University of Virginia Board of Visitors 2026. This is the citation the dataset page asks for.

**Licence note: the dataset states two licences.** The dataset record and its `LICENSE.txt` point to the Open Data Commons Attribution License (ODC-By) v1.0. The dataset's own metadata file (`ro-crate-metadata.json`) states Creative Commons Attribution-NonCommercial-ShareAlike 4.0 (CC BY-NC-SA 4.0). Until the owners clarify, treat the files in `real_sample/` as available only under the stricter terms: attribution, non-commercial use, share-alike. Full texts and links are in [LICENSES.md](LICENSES.md).

**Terms of use of the dataset.** Confidentiality; statistical and research use; no attempt to re-identify any research subject; report any inadvertent identification to the dataset's point of contact.

**What this repository did to the data.** `premo_prepare.py` joins the REDCap tables per subject, reduces each vital-sign time series to summary numbers (no raw waveforms), and writes templated instruction text. It is a modification of the data, listed in LICENSES.md.

The code in this repository has no licence file. The data files follow the dataset's terms above.

## Tech stack

Python 3, pandas, pyarrow (no UI)

---

<div dir="rtl">

الملفات التنفيذية الجاهزة (APK / HTML مبني / ZIP) تُطلب من صاحب المشروع.

</div>
