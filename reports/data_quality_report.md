# Data Quality & Governance Audit Report
## Project: Patient Readmission Analysis – 30-Day Hospital Readmission
**Prepared By:** Senior Data Analyst & Data Quality Engineer  
**Dataset Assessed:** UCI Diabetes 130-US Hospitals (1999–2008) & Synthetic Test Cohort  
**Date of Audit:** November 2026  

---

## 1. Executive Summary

This Data Quality and Governance Report provides an exhaustive audit of the patient admission dataset. High data quality is imperative in clinical analytics to ensure that readmission metrics comply with healthcare regulatory standards (such as the Centers for Medicare & Medicaid Services Hospital Readmissions Reduction Program).

All data transformation steps were executed with complete reproducibility, preserving the raw de-identified dataset intact while storing validated, standardized assets in `data/processed/`.

---

## 2. Row Counts & Ingestion Reconciliations

| Ingestion & Cleaning Stage | Row Count | Unique Patients | Delta (Rows Removed) | Compliance / Reason |
|:---|:---:|:---:|:---:|:---|
| **Raw Ingested Dataset** (`data/raw/diabetic_data.csv`) | **101,766** | 71,518 | Baseline | Full unedited UCI benchmark archive. |
| **Deduplicated Encounters** | 101,766 | 71,518 | 0 | `encounter_id` is globally unique in raw data. |
| **Gender Data Cleansing** | 101,763 | 71,515 | -3 | Removed records where `gender == 'Unknown/Invalid'`. |
| **Cleaned Real Dataset** (`data/processed/diabetic_data_cleaned.csv`) | **101,763** | 71,515 | -3 | Final baseline dataset. |
| **CMS In-Hospital Mortality Exclusions** | -1,652 | -1,580 | Excluded | Patients expired during admission (Discharge IDs 11, 19, 20, 21). |
| **CMS Hospice Transfer Exclusions** | -771 | -742 | Excluded | Palliative hospice discharges (Discharge IDs 13, 14). |
| **Eligible Index Encounters for Readmission** | **99,340** | **70,442** | **Denominator** | **Valid clinical denominator for 30-day readmissions.** |

---

## 3. Missing Value & Unknown Encoding Analysis

In raw healthcare datasets, missing values are frequently masked using placeholders such as `'?'`, `'None'`, `'nan'`, or blanks.

### Missing Field Diagnostics
| Column Name | Data Type | Missing Count (`?` / Null) | Missing Percentage (%) | Cleansing & Handling Strategy |
|:---|:---:|:---:|:---:|:---|
| `weight` | String | 98,569 | 96.86% | **Excluded from modeling:** Weight was recorded in $<3.2\%$ of encounters due to missing scales in clinical units. |
| `medical_specialty` | String | 49,949 | 49.08% | **Imputed:** Standardized to `'Missing / Unknown Specialty'`. |
| `payer_code` | String | 40,256 | 39.56% | **Imputed:** Replaced with `'Unknown Payer'` for administrative tracking. |
| `race` | String | 2,273 | 2.23% | **Categorized:** Imputed as `'Other/Unknown'` to retain encounter records. |
| `diag_3` | String | 1,423 | 1.40% | **Categorized:** Mapped to clinical category `'Other'`. |
| `diag_2` | String | 358 | 0.35% | **Categorized:** Mapped to clinical category `'Other'`. |
| `diag_1` | String | 21 | 0.02% | **Categorized:** Retained as `'Missing / Unknown'` clinical diagnosis. |
| `patient_nbr` | Integer | 0 | 0.00% | Complete in real dataset; synthetic cohort explicitly tests null handling. |
| `encounter_id` | Integer | 0 | 0.00% | 100% complete and validated. |
| `time_in_hospital` | Integer | 0 | 0.00% | 100% complete; range: 1 to 14 days. |

### Visual Representation of Missing Rates
![Missing Data Quality Chart](../figures/07_data_quality_missing.png)

---

## 4. Anomaly Detection & Record Cleansing

### 4.1 Missing Patient ID Handling
- In the real dataset, all 101,766 records have populated `patient_nbr`.
- In our unit tests and synthetic benchmark suite (`synthetic_hospital_encounters.csv`), encounter `6001` has `patient_id = NULL`.
- **Handling Rule:** The Python engine assigns `readmission_category = 'Missing Patient ID'` and flags `is_eligible_index_encounter = 0`. Missing IDs are **never** grouped together as a false cohort.

### 4.2 Duplicate Encounter Records
- The raw UCI dataset had zero duplicate encounters.
- In synthetic testing, duplicate encounter `7001` was introduced.
- **Handling Rule:** `clean_synthetic_encounters()` deduplicates on `encounter_id` keeping the first instance, reporting `duplicates_removed: 1`.

### 4.3 Inconsistent & Out-of-Order Dates
- Encounters arriving out of order (e.g., patient P009 where June 25 encounter was listed after July 20 encounter) are chronologically sorted by `[patient_id, admission_date, encounter_id]`.
- Encounters where `discharge_date < admission_date` or missing `discharge_date` (e.g. encounter `10001`) are flagged as `'Invalid Dates'` and excluded from index eligibility.

---

## 5. Readmission Flag Validation Accuracy

The 30-day readmission flag algorithm was rigorously tested against:
1. **11 Automated Unit Tests** (`tests/test_readmission_logic.py`) covering all clinical edge cases.
2. **32 Patient Manual Verification Encounters** (`reports/readmission_validation_report.csv`).

### Validation Summary:
- **Total Verification Test Cases:** 32 encounters
- **Passed Cases:** 32 / 32
- **Validation Accuracy:** **100.0%**
- **Boundary Precision:**
  - 10-Day Readmission: `PASS` (Flag = 1)
  - Exactly 30-Day Readmission: `PASS` (Flag = 1)
  - 31-Day Readmission: `PASS` (Flag = 0)
  - Transfer between Hospitals: `PASS` (Flag = 0, Category = 'Hospital Transfer')
  - In-Hospital Mortality: `PASS` (Flag = 0, Category = 'Ineligible / Expired')
  - Hospice Discharge: `PASS` (Flag = 0, Category = 'Ineligible / Hospice')

---

## 6. Dataset Limitations & Ethical Considerations

1. **HIPAA Safe Harbor De-identification:** Under privacy safe-harbor standards, patient ages are binned into 10-year ranges (`[70-80)`, etc.) and exact admission dates were omitted in the de-identified publication.
2. **Cohort Truncation:** Approximately 3,224 encounters in the raw dataset possess a target label of `<30` on their terminal encounter in this extract, indicating that their next admission occurred outside the dataset extract boundary or at an external health system.
3. **Observational vs Causal:** This dataset reflects observational clinical admissions between 1999 and 2008. High readmission rates for specific diagnoses (e.g., diabetes or circulatory conditions) indicate risk association and complexity, not direct clinical causation.
