# PreMo: تجهيز بيانات لتدريب نموذج / PreMo data preparation

![screenshot](docs/screenshot.png)

---

## العربية

### ما هو المشروع

سكربت بايثون بيجهّز بيانات مجموعة PreMo ويحوّلها لصيغة تعليمات (instruct) تصلح لتدريب نموذج: ملفات تدريب وتحقق، وتقرير جاهزية.

الصورة اللي فوق مش صورة واجهة، لأن المشروع ما فيهوش واجهة. الصورة هي المخرجات الحقيقية للسكربت في بيئة التشغيل دي، ونصها: مافيش ملفات vitals parquet في المدخل.

### اللي في المستودع

- `premo-llm-prep/premo_prepare.py`: السكربت (يحتاج `--input` و`--out`، وخيارات `--max-patients` و`--val-fraction` و`--seed`).
- نماذج مخرجات: `instruct_train_SAMPLE.jsonl`، `instruct_val_SAMPLE.jsonl`، `cases_SAMPLE.jsonl`.
- `prep_report.json`: تقرير جاهزية نموذجي.

### التشغيل

```bash
cd premo-llm-prep
python3 premo_prepare.py --input <مجلد البيانات> --out <مجلد المخرجات>
```

المتطلب: Python 3.10 أو أحدث. المدخل لازم يكون مجموعة PreMo الأصلية (ملفات vitals بصيغة parquet وجداول REDCap)، وهي مش في المستودع.

### اللي اتجرّب واللي ما اتجرّبش

اتجرّب هنا في 12 ديسمبر 2026 على Python 3:

- تشغيل السكربت بدون وسائط: طلع رسالة الاستخدام الصحيحة.
- تشغيله على `cases_SAMPLE.jsonl`: وقف بسرعة وقال `No vitals parquet files found` و`Found 0 vitals files, REDCap tables: []`. الصورة فوق من التشغيل ده بالحرف.

ما اتجرّبش:

- مافيش تحويل كامل على البيانات الحقيقية، لأن مجموعة PreMo الأصلية مش موجودة في المستودع ولا في بيئة التشغيل.
- مافيش تدريب نموذج على المخرجات.
- أسماء ملفات النماذج `_SAMPLE` مش مخرجات تشغيل هنا، ومفيش ادعاء إنها من بيانات حقيقية.

### الملفات الجاهزة على Drive

https://drive.google.com/drive/folders/1fS9QmLc86KwMPlymNAnDtq5DeSofnq_-

- مجلد `premo-llm-prep` فيه نفس الملفات

---

## English

### What this is

A Python script that prepares the PreMo dataset and converts it into an instruction (instruct) format suitable for model training: training and validation files, plus a readiness report.

The image above is not a UI screenshot, because the project has no interface. It is the script's real output in this environment, which says there are no vitals parquet files in the input.

### What is in the repository

- `premo-llm-prep/premo_prepare.py`: the script (needs `--input` and `--out`, with optional `--max-patients`, `--val-fraction`, `--seed`).
- Sample outputs: `instruct_train_SAMPLE.jsonl`, `instruct_val_SAMPLE.jsonl`, `cases_SAMPLE.jsonl`.
- `prep_report.json`: a sample readiness report.

### How to run

```bash
cd premo-llm-prep
python3 premo_prepare.py --input <data folder> --out <output folder>
```

Requirement: Python 3.10 or newer. The input has to be the original PreMo dataset (vitals parquet files and REDCap tables), which is not in this repository.

### What was tested and what was not

Tested here on December 12, 2026, on Python 3:

- Ran the script with no arguments: it printed its correct usage message.
- Ran it against `cases_SAMPLE.jsonl`: it stopped immediately with `No vitals parquet files found` and `Found 0 vitals files, REDCap tables: []`. The image above is that run, verbatim.

Not tested:

- No full conversion on the real data, because the original PreMo dataset is neither in the repository nor in this environment.
- No model training on the output.
- The `_SAMPLE` files are not outputs of this run, and nothing here claims they came from real data.

### Files on Drive

https://drive.google.com/drive/folders/1fS9QmLc86KwMPlymNAnDtq5DeSofnq_-

- The `premo-llm-prep` folder holds the same files
