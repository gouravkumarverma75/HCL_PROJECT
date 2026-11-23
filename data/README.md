# Dataset Documentation & Download Guide

## 1. Overview
This directory contains raw and processed data assets for the **Patient Readmission Analysis** project. 

In healthcare analytics and data privacy compliance (HIPAA), datasets are treated under strict privacy standards. This repository uses the clinical research benchmark dataset from UCI Machine Learning Repository while also providing a benchmark synthetic dataset designed with exact timestamps for SQL self-join logic and edge-case unit testing.

---

## 2. Real Dataset: UCI Diabetes 130-US Hospitals (1999–2008)

- **Source**: UCI Machine Learning Repository
- **URL**: [UCI Diabetes 130-US Hospitals](https://archive.ics.uci.edu/dataset/296/diabetes+130+us+hospitals+for+years+1999+2008)
- **Direct Zip Archive**: `https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip`
- **Citation**: Strack, B., DeShazo, J. P., Gennings, C., Olmo, J. L., Balasubramanian, S., et al. (2014). *Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Records*. BioMed Research International, vol. 2014, Article ID 781670.
- **Scope**: 101,766 hospital encounters across 71,518 unique diabetic patients admitted to 130 US hospitals over a 10-year span (1999–2008).
- **Files in Raw Directory**:
  - `data/raw/diabetic_data.csv`: 101,766 rows, 50 columns.
  - `data/raw/IDS_mapping.csv`: ID mapping for admission type, discharge disposition, and admission source.

### Automated Download Instructions
To re-download the real dataset via terminal:
```bash
curl -sSL -o data/raw/diabetes.zip "https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip"
unzip -o data/raw/diabetes.zip -d data/raw/
```

### Important Real Dataset Consideration: Dates & Readmission
- Under HIPAA Safe Harbor de-identification, the authors binned patient age into 10-year brackets (`[0-10)`, `[10-20)`, etc.) and omitted exact calendar dates of admission and discharge.
- Each patient's encounters are sequenced chronologically by `encounter_id`.
- The dataset provides a de-identified target column `readmitted`:
  - `<30`: Patient was readmitted to the hospital within 30 days after discharge.
  - `>30`: Patient was readmitted after more than 30 days.
  - `NO`: No readmission recorded.
- In `data/processed/diabetic_data_cleaned.csv`, this real benchmark dataset is cleaned, standardized, and enriched with clinical categorization.

---

## 3. Synthetic Benchmark & Edge-Case Dataset (`synthetic_hospital_encounters.csv`)

To rigorously test our **Python 30-day readmission engine** and execute **Oracle SQL Self-Joins** using explicit date math (`admission_date` and `discharge_date`), we provide a dedicated synthetic hospital encounters dataset:
- **Location**: `data/raw/synthetic_hospital_encounters.csv`
- **Purpose**:
  1. Automated edge case unit testing (`tests/test_readmission_logic.py`).
  2. 20-patient manual verification report with exact calendar dates (`reports/readmission_validation_report.csv`).
  3. Controlled validation of 10 clinical and administrative edge cases:
     - 10-day readmission (positive 30-day flag)
     - Exactly 30 days readmission (boundary condition - positive)
     - 31 days readmission (boundary condition - negative)
     - Single admission patients (no readmission)
     - Multiple readmissions in rapid succession (chain of admissions)
     - Missing patient ID (null handling)
     - Duplicate encounter IDs (data quality handling)
     - Hospital-to-hospital transfers (disposition 2 / acute care transfer)
     - Encounters arriving out of chronological order (sorting requirement)
     - Missing discharge date records (data validity check)

---

## 4. Full Temporal Hospital Dataset (`hospital_encounters_cleaned.csv`)

For the full enterprise Oracle SQL database star schema and Power BI analytics dashboard:
- **Location**: `data/processed/hospital_encounters_cleaned.csv`
- **Methodology**: Modeled using the 101,766 clinical encounters of the real UCI dataset, anchored across the 10-year study window (1999–2008). 
- Every patient's encounter ordering, exact `time_in_hospital` (length of stay), patient demographics, clinical diagnoses, and readmission intervals are preserved with full date integrity.
- Enables complete SQL queries: date dimension joins, month-by-month trends, self-join intervals, and Power BI time-intelligence DAX measures.

---

## 5. Directory Structure
```
data/
├── raw/
│   ├── diabetic_data.csv                   # Real UCI 101,766 raw records
│   ├── IDS_mapping.csv                     # Real code description mappings
│   ├── synthetic_hospital_encounters.csv   # Controlled synthetic test cohort
│   └── dataset_download_guide.md           # Standalone download guide
├── processed/
│   ├── diabetic_data_cleaned.csv           # Cleaned real UCI dataset
│   ├── hospital_encounters_cleaned.csv     # Full temporal dataset for SQL/Power BI
│   ├── dim_patient.csv                     # Dimension table: Patients
│   ├── dim_date.csv                        # Dimension table: Calendar dates
│   ├── dim_diagnosis.csv                   # Dimension table: ICD-9 categories
│   └── dim_admission_type.csv              # Dimension table: Admission types
└── README.md                               # This file
```
