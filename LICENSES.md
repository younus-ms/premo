# Licences and attribution

## Dataset: PreMo

**Cite as:** German Mesner, Ian, 2026, "PreMo: A Clinical and Vital Sign Dataset of Very-Low-Birth Weight Infants from 4 Neonatal Intensive Care Units", https://doi.org/10.18130/V3/KCBTMS, University of Virginia Dataverse, V1.

**Copyright notice (from the dataset metadata):** University of Virginia Board of Visitors 2026.

**Where the data is:** `premo-llm-prep/real_sample/` holds a small derived sample (9 infants). The full dataset is not in this repository; `premo-llm-prep/fetch_premo.py` downloads it from the Dataverse to your own machine.

### Two licences are stated for this dataset

| Where | Licence |
|---|---|
| The dataset record and its `LICENSE.txt` | Open Data Commons Attribution License (ODC-By) v1.0, <https://opendatacommons.org/licenses/by/1-0/>. The record says: "Please use the data citation shown on the dataset page." |
| The dataset's own metadata, `ro-crate-metadata.json` | Creative Commons Attribution-NonCommercial-ShareAlike 4.0, <https://creativecommons.org/licenses/by-nc-sa/4.0/> |

These are not the same. Until the dataset owners say which applies, the files in `real_sample/` are offered here only under the stricter terms: give attribution, no commercial use, and share any adaptation under the same terms. A copy of the ODC-By text as published with the dataset is in `premo-llm-prep/real_sample/PreMo-LICENSE-ODC-By.txt`.

### ODC-By attribution text

This repository contains information from the PreMo dataset (University of Virginia Dataverse, https://doi.org/10.18130/V3/KCBTMS), which is made available under the Open Data Commons Attribution License (ODC-By) v1.0.

### Terms of use of the dataset

Confidentiality; statistical and research use only; no use of the data to re-identify any research subject; make no use of the identity of any subject discovered inadvertently, and report such a discovery to the dataset's point of contact. The dataset describes the data as de-identified. This repository does not claim the data is anonymous.

### Modification notice

The files in `premo-llm-prep/real_sample/` are modified from the original data. They were produced by `premo-llm-prep/premo_prepare.py`, which:

- joins the REDCap tables (demographic and perinatal, discharge and outcomes, intubation, sepsis or NEC) per subject;
- reduces each patient's vital-sign time series (heart rate, SpO2) to derived values: monitoring hours, start and end age in days, sample count, mean, standard deviation, minimum, 5th and 95th percentile and maximum, percent missing, percent of time below or above set thresholds, and the number of desaturation events of at least 30 seconds;
- drops raw waveforms and writes templated English instruction text (summaries, profiles, question-and-answer pairs) built from those fields.

The original files are not changed or redistributed here. The sample is for demonstrating the script.

## Synthetic data

`premo-llm-prep/synthetic_sample_output/` was produced by `make_synthetic_sample.py` from random numbers (fixed seed). No record in it comes from PreMo or any real person. The PreMo attribution line that `premo_prepare.py` writes into every output record is written by the script on every run; in the synthetic folder it does not mean the data is PreMo data.

## Code

The scripts in this repository (`premo_prepare.py`, `make_synthetic_sample.py`, `fetch_premo.py`) have no licence file.
