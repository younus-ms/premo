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

<table>
<tr><td align="center"><img src="docs/screenshots/01-cli-help.png" width="440" alt="CLI help"><br><sub>مساعدة الأوامر · CLI help</sub></td><td align="center"><img src="docs/screenshots/02-cli-run.png" width="440" alt="Run on synthetic data"><br><sub>تشغيل على بيانات اصطناعية · Run with no input data</sub></td></tr>
<tr><td align="center"><img src="docs/screenshots/03-report.png" width="440" alt="A training example"><br><sub>مثال تدريب اصطناعي · A synthetic training example</sub></td><td></td></tr>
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

# try it with synthetic data (no download needed)
python3 make_synthetic_sample.py --out synthetic_input
python3 premo_prepare.py --input synthetic_input --out sample_output

# with the real PreMo files (download them from the UVA Dataverse, doi:10.18130/V3/KCBTMS)
python3 premo_prepare.py --input <data-folder> --out out/ --val-fraction 0.05
```

<div dir="rtl">

الصور فوق مخرجات حقيقية للسكربت، لكن على بيانات **اصطناعية بالكامل** ولّدها `make_synthetic_sample.py` (أرقام عشوائية بذرة ثابتة، ولا سجل فيها من بيانات PreMo الحقيقية). بيانات PreMo الحقيقية مش داخل الريبو.

</div>

The images are real script output, but on **fully synthetic sample data** produced by `make_synthetic_sample.py` (random values, fixed seed; no record comes from the real PreMo dataset). The real PreMo data is not in this repository. The attribution line in the output is written by the script on every run and does not mean the sample is PreMo data.

## Tech stack

Python 3, pandas, pyarrow (no UI)

---

<div dir="rtl">

الملفات التنفيذية الجاهزة (APK / HTML مبني / ZIP) تُطلب من صاحب المشروع.

</div>
