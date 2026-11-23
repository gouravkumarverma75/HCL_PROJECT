# Problem Statement & Clinical Context
## Project: Patient Readmission Analysis – 30-Day Hospital Readmission Prediction & Analysis
**Domain:** Healthcare Inpatient Analytics & Health Informatics  
**Framework:** Centers for Medicare & Medicaid Services (CMS) Hospital Readmissions Reduction Program (HRRP)

---

## 1. Background & Clinical Significance

Inpatient hospital readmissions within 30 days of discharge are a critical barometer of healthcare quality, patient safety, and care transition efficiency. 

When a patient is discharged from an acute inpatient stay only to be readmitted within several days or weeks, it frequently signals:
- Incomplete clinical stabilization prior to discharge.
- Inadequate or confusing discharge instructions.
- Adverse medication events or lack of medication reconciliation.
- Gaps in outpatient care coordination, primary care follow-up, or home support.
- Unmanaged chronic disease exacerbations (e.g., congestive heart failure, diabetes ketoacidosis, chronic obstructive pulmonary disease).

---

## 2. Regulatory & Financial Drivers (CMS HRRP)

Under Section 3025 of the **Affordable Care Act (ACA)**, the **Centers for Medicare & Medicaid Services (CMS)** established the **Hospital Readmissions Reduction Program (HRRP)** in 2012. 

Key provisions include:
1. **Financial Penalties:** CMS reduces Medicare base operating payments (up to a **3.0% penalty across all Medicare inpatient revenue**) for hospitals exhibiting excess readmission rates compared to the national average.
2. **Quality Transparency:** Hospital readmission rates are publicly reported on Hospital Compare, directly impacting hospital prestige, patient consumer choice, and commercial payer contracting.
3. **Capacity & Resource Strain:** Avoidable return visits occupy scarce inpatient beds, escalate emergency department overcrowding, and increase avoidable healthcare expenditures.

---

## 3. Project Objectives

This analytics project delivers an end-to-end descriptive and diagnostic healthcare intelligence framework to help hospital clinical and operational leadership answer six key questions:

1. **Overall Frequency:** What proportion of eligible hospital discharges result in an unplanned return visit within 30 days?
2. **Demographic Disparities:** Which age cohorts and demographic groups experience elevated readmission risk?
3. **Clinical Diagnosis Associations:** Which primary and secondary clinical diagnoses generate the highest readmission rates and absolute readmission volumes?
4. **Utilization Concentration:** What proportion of unique patients account for repeat admissions, and how does inpatient utilization distribute across patient cohorts?
5. **Operational Levers:** How do inpatient length of stay, admission channels (emergency vs elective), and medication intensity interact with readmission probabilities?
6. **Data Integrity & Reconciliation:** How can complex clinical exclusion criteria (mortality, hospice, acute transfers) be consistently modeled across Python, Oracle SQL, and Power BI?

---

## 4. Analytical Scope & Governance Boundary

- **In Scope:** Descriptive and diagnostic healthcare analytics, data pipeline engineering, SQL self-joins, star schema modeling, interactive dashboard visualization, and data quality validation.
- **Out of Scope:** Clinical diagnosis, direct bedside treatment recommendations, or altering individual patient care plans. This tool is designed for health systems management, population health directors, and clinical quality committees.
