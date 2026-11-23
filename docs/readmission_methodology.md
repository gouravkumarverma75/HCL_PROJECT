# 30-Day Hospital Readmission Methodology & Algorithm
## Project: Patient Readmission Analysis – 30-Day Hospital Readmission
**Standards Reference:** CMS Hospital Readmissions Reduction Program (HRRP) & National Quality Forum (NQF)

---

## 1. Overview of Methodology

The determination of whether a hospital encounter is followed by a **30-day unplanned readmission** requires a deterministic, sequence-aware algorithm. 

In healthcare claims and electronic medical records (EMR), individual patients experience distinct admissions over time. Simply matching patients by ID without date sorting or eligibility validation yields erroneous readmission rates.

---

## 2. The 6-Step Readmission Engine Algorithm

```mermaid
flowchart TD
    A["Raw Encounter Ingested"] --> B{"Valid Patient ID & Dates?"}
    B -- "No (Null ID / Corrupt Dates)" --> C["Exclude: Flag as Invalid / Un-evaluable"]
    B -- "Yes" --> D{"CMS Ineligibility Check:<br>Expired or Hospice?"}
    D -- "Yes (Disposition 11,13,14,19,20,21)" --> E["Exclude from Index Denominator:<br>Is_Eligible_Index = 0"]
    D -- "No" --> F["Sort Patient Encounters:<br>Patient_ID ASC, Admission_Date ASC, Encounter_ID ASC"]
    F --> G["Fetch Immediate Next Admission:<br>Next_Admission_Date"]
    G --> H{"Next Admission Exists?"}
    H -- "No" --> I["Readmission_Flag = 0<br>Category: No Readmission"]
    H -- "Yes" --> J["Calculate Day Delta:<br>Days = Next_Admission_Date - Discharge_Date"]
    J --> K{"Is Encounter an Acute Transfer?<br>(Disposition = 2 & Days <= 1)"}
    K -- "Yes" --> L["Exclude as Index Discharge:<br>Category: Hospital Transfer"]
    K -- "No" --> M{"Days Between Visits"}
    M -- "0 <= Days <= 30" --> N["Readmission_Flag = 1<br>Category: Readmitted <= 30 Days"]
    M -- "Days > 30" --> O["Readmission_Flag = 0<br>Category: Readmitted > 30 Days"]
    M -- "Days < 0 (Overlapping)" --> P["Data Error:<br>Overlapping Dates"]
```

### Detailed Logic Breakdown:

1. **Patient Cohort Isolation:**  
   Group encounter records by `Patient_ID`. Records with missing or blank patient IDs are **never** grouped together; each is isolated and flagged as un-evaluable (`Is_Eligible_Index = 0`).
2. **Chronological Sorting:**  
   Within each patient, encounters are sorted in ascending order by `Admission_Date` followed by `Encounter_ID`. This guarantees that encounters arriving out of date order are evaluated in true clinical sequence.
3. **CMS Index Eligibility Verification:**  
   Check the encounter's discharge disposition:
   - If the patient expired during hospitalization (`discharge_disposition_id` $\in \{11, 19, 20, 21\}$), the patient cannot clinically be readmitted. Mark `Is_Eligible_Index = 0` and `Readmission_Category = 'Ineligible / Expired'`.
   - If the patient was discharged to hospice (`discharge_disposition_id` $\in \{13, 14\}$), mark `Is_Eligible_Index = 0` and `Readmission_Category = 'Ineligible / Hospice'`.
4. **Acute Care Hospital Transfer Handling:**  
   If a patient is discharged to another short-term acute care hospital (`discharge_disposition_id == 2`) and admitted on the same day or next day ($\le 1$ day), this represents a transfer of acute care rather than an independent hospital readmission discharge. Mark `Readmission_Category = 'Hospital Transfer'` and `Is_Eligible_Index = 0`.
5. **Day Delta Calculation:**  
   For eligible index encounter $i$, identify immediate subsequent encounter $i+1$:
   $$\text{Days to Next Admission} = \text{Next Admission Date}_{i+1} - \text{Current Discharge Date}_i$$
6. **30-Day Boundary Classification:**  
   - If $0 \le \text{Days to Next Admission} \le 30$:
     `Readmission_Flag = 1` and `Readmission_Category = 'Readmitted <= 30 Days'`.
   - If $\text{Days to Next Admission} > 30$:
     `Readmission_Flag = 0` and `Readmission_Category = 'Readmitted > 30 Days'`.
   - If no subsequent encounter exists:
     `Readmission_Flag = 0` and `Readmission_Category = 'No Readmission'`.

---

## 3. Critical Edge Case Solutions

| Scenario | Challenge | Algorithmic Solution | Expected Outcome |
|:---|:---|:---|:---:|
| **10-Day Return** | Standard readmission | Evaluated within $[0, 30]$ day window | `Readmission_Flag = 1` |
| **Day 30 Return** | Exact boundary condition | $\text{Days} = 30$ included in $[0, 30]$ | `Readmission_Flag = 1` |
| **Day 31 Return** | Exact boundary beyond window | $\text{Days} = 31 > 30$ | `Readmission_Flag = 0` |
| **Single Admission** | No subsequent encounter | `Next_Admission_Date` is NULL | `Readmission_Flag = 0` |
| **Multiple Encounters in 30 Days** | Patient visits on Day 1, Day 12, Day 24 | Evaluates each encounter against immediate next encounter | Day 1 $\rightarrow$ Flag 1; Day 12 $\rightarrow$ Flag 1; Day 24 $\rightarrow$ Flag 0 |
| **Missing Patient ID** | Record has null identifier | Do not aggregate into common bucket | Flag 0, Category: 'Missing Patient ID' |
| **Duplicate Encounter Records** | Exact encounter re-ingested | Deduplicate on `encounter_id` before processing | 1 record retained, 0 duplicates |
| **Hospital Transfer** | Discharged with disposition 2 | Acute care continuum | Flag 0, Category: 'Hospital Transfer' |
| **Out-of-Order Dates** | Encounter arrival latency | Explicit multi-key sorting by admission date | Resolved to chronological order |
| **Missing Discharge Date** | Incomplete EMR record | $\text{Discharge Date}$ is null | Excluded from index eligibility |

---

## 4. Distinction: UCI Benchmark Readmitted Field vs Engineered Temporal Flag

- **UCI Original Target (`readmitted`):** The raw UCI de-identified dataset contains a categorical column with values `<30`, `>30`, and `NO`. This was derived by the original study authors from their source hospital database prior to removing exact calendar dates for HIPAA de-identification.
- **Engineered Flag (`readmission_flag`):** Calculated from explicit calendar admission and discharge dates via our Python engine and Oracle SQL self-join.
- In `data/processed/diabetic_data_cleaned.csv`, both representations are clearly delineated and preserved, allowing cross-validation and auditability.
