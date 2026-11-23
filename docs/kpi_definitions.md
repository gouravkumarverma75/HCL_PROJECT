# Key Performance Indicator (KPI) Definitions & Methodology
## Project: Patient Readmission Analysis – 30-Day Hospital Readmission

This document establishes the official definitions, mathematical formulas, inclusion/exclusion rules, and clinical rationale for all KPIs across Python, Oracle SQL, and Power BI.

---

## 1. 30-Day Hospital Readmission Rate (%)

### Definition
The percentage of eligible index inpatient hospital discharges that are followed by an unplanned acute readmission to a hospital within 30 days of discharge.

### Mathematical Formulation
$$\text{30-Day Readmission Rate} = \left( \frac{\text{Eligible Index Encounters Followed by Readmission } \le 30 \text{ Days}}{\text{Total Eligible Index Encounters}} \right) \times 100$$

### Denominator: Eligible Index Encounters
An acute inpatient encounter meeting all the following criteria:
- **Valid Patient Identifier:** Must have a populated, non-null patient identifier.
- **Valid Chronology:** Must have complete admission and discharge dates where $\text{Discharge Date} \ge \text{Admission Date}$.
- **CMS Mortality Exclusion:** Patient did NOT expire during hospitalization (Discharge Disposition IDs: 11, 19, 20, 21).
- **CMS Hospice Exclusion:** Patient was NOT discharged to home or facility hospice care (Discharge Disposition IDs: 13, 14).
- **Hospital Transfer Exclusion:** Patient was NOT transferred directly to another short-term acute care hospital (Discharge Disposition ID: 2).

### Numerator: 30-Day Readmissions
An eligible index encounter where the patient has a subsequent hospital admission satisfying:
$$0 \le (\text{Next Admission Date} - \text{Index Discharge Date}) \le 30 \text{ Days}$$

---

## 2. Total Hospital Encounters
- **Definition:** The unadjusted count of all inpatient admission records recorded in the hospital database during the specified measurement period.
- **Formula:** $\text{Count}(Encounter\_ID)$
- **Business Purpose:** Measures total inpatient bed throughput and operational volume.

---

## 3. Total Unique Patients
- **Definition:** The distinct count of individual patients admitted to the hospital system during the measurement period.
- **Formula:** $\text{DistinctCount}(Patient\_Key)$
- **Business Purpose:** Determines population health reach and patient cohort size.

---

## 4. Average Length of Stay (ALOS)
- **Definition:** The arithmetic mean duration in days from hospital admission to discharge across inpatient encounters.
- **Formula:** 
$$\text{ALOS} = \frac{\sum (\text{Discharge Date} - \text{Admission Date})}{\text{Total Encounters}}$$
- **Business Purpose:** Key indicator of hospital bed efficiency, clinical resource utilization, and patient complexity.

---

## 5. Multiple Admission Patient % (High-Utilizer Concentration)
- **Definition:** The proportion of unique patients who experienced 2 or more inpatient admissions during the study window.
- **Formula:**
$$\text{Multi-Admission Patient \%} = \left( \frac{\text{Count of Patients with } \ge 2 \text{ Encounters}}{\text{Total Unique Patients}} \right) \times 100$$
- **Business Purpose:** Identifies patient cohort driving recurrent inpatient utilization for enrollment in intensive case management.

---

## 6. Readmission Rate by Demographic / Clinical Subgroup
- **Definition:** The 30-day readmission rate calculated within specific categorical partitions (e.g., Age Cohort, Clinical Diagnosis, Admission Type).
- **Formula:**
$$\text{Subgroup Readmission Rate} = \left( \frac{\text{Eligible Readmissions in Subgroup } i}{\text{Eligible Index Encounters in Subgroup } i} \right) \times 100$$

---

## 7. Cross-Platform Formula Reconciliation Table

| Metric Name | Python Function / Column | Oracle SQL Syntax | Power BI DAX Measure |
|:---|:---|:---|:---|
| **Total Encounters** | `len(df)` | `COUNT(Encounter_ID)` | `[Total Encounters]` |
| **Total Patients** | `df['patient_nbr'].nunique()` | `COUNT(DISTINCT Patient_Key)` | `[Total Patients]` |
| **Eligible Encounters** | `(df['is_eligible_index_encounter'] == 1).sum()` | `SUM(CASE WHEN Is_Eligible_Index = 1 THEN 1 ELSE 0 END)` | `[Eligible Index Encounters]` |
| **30-Day Readmissions** | `((df['is_eligible'] == 1) & (df['readm_30'] == 1)).sum()` | `SUM(CASE WHEN Is_Eligible_Index = 1 AND Readmission_Flag = 1 THEN 1 ELSE 0 END)` | `[Total 30-Day Readmissions]` |
| **Readmission Rate %** | `(readm / eligible) * 100` | `ROUND((readm / eligible) * 100, 2)` | `[30-Day Readmission Rate]` |
| **Average Length of Stay** | `df['length_of_stay'].mean()` | `ROUND(AVG(Length_Of_Stay), 2)` | `[Average Length of Stay]` |
