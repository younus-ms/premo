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
<tr><td align="center"><img src="docs/screenshots/01-cli-help.png" width="440" alt="CLI help"><br><sub>مساعدة الأوامر · CLI help</sub></td><td align="center"><img src="docs/screenshots/02-cli-run.png" width="440" alt="Run with no input data"><br><sub>تشغيل بدون بيانات مدخل · Run with no input data</sub></td></tr>
<tr><td align="center"><img src="docs/screenshots/03-report.png" width="440" alt="Readiness report"><br><sub>تقرير جاهزية · Readiness report</sub></td><td></td></tr>
</table>

<div dir="rtl">

## المزايا

- تحويل بيانات PreMo لصيغة instruct
- تقسيم تدريب/تحقق بنسبة قابلة للضبط
- حد أقصى لعدد الملفات المعالجة
- بذرة ثابتة لتكرار النتيجة
- تقرير جاهزية بصيغة JSON
- بدون اعتماديات ثقيلة

</div>

## Features

- Converts PreMo data into instruction format
- Configurable train/validation split
- A cap on how many files are processed
- Fixed seed for reproducible output
- A JSON readiness report
- No heavy dependencies

<div dir="rtl">

## التشغيل

</div>

```bash
python3 premo_prepare.py --input <data-folder> --out out/ --val-fraction 0.05
```

<div dir="rtl">

الصور فوق مخرجات حقيقية للسكربت في بيئة التشغيل: مساعدة الأوامر، ثم تشغيل بدون بيانات مدخل، ثم تقرير جاهزية نموذجي من المستودع.

</div>

The images are real script output: the CLI help, a run with no input data, and the sample readiness report kept in the repository.

## Tech stack

Python 3 (standard library, no UI)

---

<div dir="rtl">

الملفات التنفيذية الجاهزة (APK / HTML مبني / ZIP) تُطلب من صاحب المشروع.

</div>
