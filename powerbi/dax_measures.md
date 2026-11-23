# Power BI DAX Measures Library
## Project: Patient Readmission Analysis – 30-Day Hospital Readmission
**Health System Analytics | Enterprise Star Schema Model**

---

### Data Model Architecture Reference
- **Fact Table:** `FACT_ENCOUNTERS`
- **Dimension Tables:** `DIM_PATIENT`, `DIM_DATE`, `DIM_DIAGNOSIS`, `DIM_ADMISSION_TYPE`
- **Relationships:**
  - `FACT_ENCOUNTERS[Patient_Key]` $\rightarrow$ `DIM_PATIENT[Patient_Key]` (1:*)
  - `FACT_ENCOUNTERS[Admission_Date_Key]` $\rightarrow$ `DIM_DATE[Date_Key]` (1:*)
  - `FACT_ENCOUNTERS[Diagnosis_Key]` $\rightarrow$ `DIM_DIAGNOSIS[Diagnosis_Key]` (1:*)
  - `FACT_ENCOUNTERS[Admission_Type_Key]` $\rightarrow$ `DIM_ADMISSION_TYPE[Admission_Type_Key]` (1:*)

---

## 1. Base Volume Measures

### Total Encounters
```dax
Total Encounters = 
COUNTROWS(FACT_ENCOUNTERS)
```
*Format: `#,##0` | Measures total hospital inpatient encounters.*

### Total Unique Patients
```dax
Total Patients = 
DISTINCTCOUNT(FACT_ENCOUNTERS[Patient_Key])
```
*Format: `#,##0` | Distinct individual patients served.*

### Eligible Index Encounters
```dax
Eligible Index Encounters = 
CALCULATE(
    COUNTROWS(FACT_ENCOUNTERS),
    FACT_ENCOUNTERS[Is_Eligible_Index] = 1
)
```
*Format: `#,##0` | CMS-eligible index discharges (excludes in-hospital mortality and hospice transfers).*

### Ineligible Excluded Encounters
```dax
Ineligible Excluded Encounters = 
CALCULATE(
    COUNTROWS(FACT_ENCOUNTERS),
    FACT_ENCOUNTERS[Is_Eligible_Index] = 0
)
```
*Format: `#,##0` | Encounters excluded per CMS HRRP guidelines.*

---

## 2. 30-Day Readmission Measures

### Total 30-Day Readmissions
```dax
Total 30-Day Readmissions = 
CALCULATE(
    COUNTROWS(FACT_ENCOUNTERS),
    FACT_ENCOUNTERS[Is_Eligible_Index] = 1,
    FACT_ENCOUNTERS[Readmission_Flag] = 1
)
```
*Format: `#,##0` | Total eligible index encounters followed by an unplanned readmission within $\le 30$ days.*

### 30-Day Hospital Readmission Rate (%)
```dax
30-Day Readmission Rate = 
DIVIDE(
    [Total 30-Day Readmissions],
    [Eligible Index Encounters],
    0
)
```
*Format: `0.00%` | Official CMS benchmark hospital readmission rate.*

### Non-Readmission Encounters
```dax
Non-Readmission Encounters = 
CALCULATE(
    COUNTROWS(FACT_ENCOUNTERS),
    FACT_ENCOUNTERS[Is_Eligible_Index] = 1,
    FACT_ENCOUNTERS[Readmission_Flag] = 0
)
```
*Format: `#,##0` | Eligible encounters without a 30-day readmission.*

---

## 3. Length of Stay (LOS) & Utilization Measures

### Average Length of Stay (Days)
```dax
Average Length of Stay = 
AVERAGE(FACT_ENCOUNTERS[Length_Of_Stay])
```
*Format: `0.0` days | Average inpatient days per encounter.*

### Readmitted Average Length of Stay
```dax
Readmitted Avg LOS = 
CALCULATE(
    AVERAGE(FACT_ENCOUNTERS[Length_Of_Stay]),
    FACT_ENCOUNTERS[Is_Eligible_Index] = 1,
    FACT_ENCOUNTERS[Readmission_Flag] = 1
)
```
*Format: `0.0` days | Average initial length of stay for patients who were subsequently readmitted.*

### Non-Readmitted Average Length of Stay
```dax
Non-Readmitted Avg LOS = 
CALCULATE(
    AVERAGE(FACT_ENCOUNTERS[Length_Of_Stay]),
    FACT_ENCOUNTERS[Is_Eligible_Index] = 1,
    FACT_ENCOUNTERS[Readmission_Flag] = 0
)
```
*Format: `0.0` days.*

---

## 4. Multi-Visit Patient & Utilization Tiers

### Patients with Multiple Admissions
```dax
Patients With Multiple Admissions = 
COUNTROWS(
    FILTER(
        VALUES(FACT_ENCOUNTERS[Patient_Key]),
        CALCULATE(COUNT(FACT_ENCOUNTERS[Encounter_ID])) > 1
    )
)
```
*Format: `#,##0` | Patients with 2 or more inpatient admissions.*

### Multiple Admission Patient %
```dax
Multiple Admission Patient % = 
DIVIDE(
    [Patients With Multiple Admissions],
    [Total Patients],
    0
)
```
*Format: `0.0%` | Proportion of patient population with repeat hospital utilization.*

---

## 5. Time Intelligence & Trend Measures

### Prior Month (PM) Readmissions
```dax
Readmissions PM = 
CALCULATE(
    [Total 30-Day Readmissions],
    PREVIOUSMONTH(DIM_DATE[Full_Date])
)
```
*Format: `#,##0`.*

### Month-over-Month (MoM) Readmission Growth %
```dax
Readmissions MoM Growth % = 
DIVIDE(
    [Total 30-Day Readmissions] - [Readmissions PM],
    [Readmissions PM],
    0
)
```
*Format: `+0.0%;-0.0%;0.0%`.*

### 6-Month Rolling Average Readmission Rate
```dax
Readmission Rate 6M Rolling Avg = 
CALCULATE(
    [30-Day Readmission Rate],
    DATESINPERIOD(
        DIM_DATE[Full_Date],
        LASTDATE(DIM_DATE[Full_Date]),
        -6,
        MONTH
    )
)
```
*Format: `0.00%` | Smoothed clinical trend line.*

---

## 6. Clinical Risk & Demographic Measures

### Geriatric (71+) Readmission Rate %
```dax
Geriatric Readmission Rate = 
CALCULATE(
    [30-Day Readmission Rate],
    DIM_PATIENT[Age_Group] = "71+"
)
```
*Format: `0.00%`.*

### Diabetic Primary Readmission Rate %
```dax
Diabetic Readmission Rate = 
CALCULATE(
    [30-Day Readmission Rate],
    DIM_DIAGNOSIS[Primary_Diagnosis] = "Diabetes"
)
```
*Format: `0.00%`.*

### High Medication Readmission Rate (Polypharmacy)
```dax
Polypharmacy Readmission Rate = 
CALCULATE(
    [30-Day Readmission Rate],
    FACT_ENCOUNTERS[Num_Medications] >= 15
)
```
*Format: `0.00%`.*
