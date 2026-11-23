# Oracle SQL Database Architecture & Star Schema Design
## Project: Patient Readmission Analysis – 30-Day Hospital Readmission

This document outlines the relational database architecture, dimensional modeling principles, constraints, and table relationships designed for Oracle Database and Power BI.

---

## 1. Dimensional Architecture: Star Schema

To optimize analytical query performance, simplify DAX measure creation, and ensure fast drill-down in Power BI, the database follows a **Star Schema** architecture.

A star schema consists of a single central fact table (`FACT_ENCOUNTERS`) containing foreign keys and quantitative measurements, surrounded by dedicated dimension tables containing descriptive attributes.

---

## 2. Mermaid Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    DIM_PATIENT ||--o{ FACT_ENCOUNTERS : "receives care"
    DIM_DATE ||--o{ FACT_ENCOUNTERS : "admitted on"
    DIM_DATE ||--o{ FACT_ENCOUNTERS : "discharged on"
    DIM_DIAGNOSIS ||--o{ FACT_ENCOUNTERS : "diagnosed with"
    DIM_ADMISSION_TYPE ||--o{ FACT_ENCOUNTERS : "admitted via"

    FACT_ENCOUNTERS {
        NUMBER Encounter_ID PK
        NUMBER Patient_Key FK
        NUMBER Admission_Date_Key FK
        NUMBER Discharge_Date_Key FK
        DATE Admission_Date
        DATE Discharge_Date
        NUMBER Diagnosis_Key FK
        NUMBER Admission_Type_Key FK
        NUMBER Length_Of_Stay
        NUMBER Readmission_Flag
        NUMBER Is_Eligible_Index
        NUMBER Days_To_Next_Admission
        VARCHAR2 Readmission_Category
        NUMBER Num_Medications
        NUMBER Num_Lab_Procedures
        NUMBER Num_Procedures
    }

    DIM_PATIENT {
        NUMBER Patient_Key PK
        VARCHAR2 Patient_ID UK
        NUMBER Age
        VARCHAR2 Age_Group
        VARCHAR2 Gender
        VARCHAR2 Race
    }

    DIM_DATE {
        NUMBER Date_Key PK
        DATE Full_Date UK
        NUMBER Day
        NUMBER Month
        VARCHAR2 Month_Name
        NUMBER Quarter
        NUMBER Year
    }

    DIM_DIAGNOSIS {
        NUMBER Diagnosis_Key PK
        VARCHAR2 Primary_Diagnosis
        VARCHAR2 Secondary_Diagnosis
    }

    DIM_ADMISSION_TYPE {
        NUMBER Admission_Type_Key PK
        VARCHAR2 Admission_Type UK
    }
```

---

## 3. Relational Table Specifications

### Central Fact Table: `FACT_ENCOUNTERS`
- **Granularity:** One record per acute inpatient hospital admission.
- **Primary Key:** `Encounter_ID`
- **Foreign Keys:**
  - `Patient_Key` $\rightarrow$ `DIM_PATIENT(Patient_Key)`
  - `Admission_Date_Key` $\rightarrow$ `DIM_DATE(Date_Key)`
  - `Discharge_Date_Key` $\rightarrow$ `DIM_DATE(Date_Key)`
  - `Diagnosis_Key` $\rightarrow$ `DIM_DIAGNOSIS(Diagnosis_Key)`
  - `Admission_Type_Key` $\rightarrow$ `DIM_ADMISSION_TYPE(Admission_Type_Key)`
- **Core Metrics:** `Length_Of_Stay`, `Readmission_Flag`, `Is_Eligible_Index`, `Days_To_Next_Admission`, `Num_Medications`.

### Dimension Table: `DIM_PATIENT`
- **Granularity:** One record per unique individual patient.
- **Attributes:** Anonymized Patient ID, Age midpoint, Age Group (`0-30`, `31-50`, `51-70`, `71+`), Gender, Race.

### Dimension Table: `DIM_DATE`
- **Granularity:** One record per calendar day across the study timeframe.
- **Attributes:** Integer Date Key (YYYYMMDD), Full Date, Day, Month, Month Name, Quarter, Year.

### Dimension Table: `DIM_DIAGNOSIS`
- **Granularity:** Unique combinations of primary and secondary ICD-9 clinical categories.
- **Attributes:** Primary Diagnosis, Secondary Diagnosis.

### Dimension Table: `DIM_ADMISSION_TYPE`
- **Granularity:** Hospital admission channels (`Emergency`, `Urgent`, `Elective`, `Trauma Center`, `Newborn`).

---

## 4. Indexing & Query Optimization Strategy

In enterprise Oracle implementations, high-performance execution of self-joins and analytical aggregations requires targeted indexing:

1. **Self-Join Composite Index:**
   ```sql
   CREATE INDEX IDX_FACT_PT_DATES ON FACT_ENCOUNTERS(Patient_Key, Admission_Date, Discharge_Date);
   ```
   Accelerates the relational self-join by enabling index range scans when filtering by patient and date intervals.
2. **Foreign Key B-Tree Indexes:**
   Indexes on all foreign keys (`Patient_Key`, `Admission_Date_Key`, `Diagnosis_Key`, `Admission_Type_Key`) eliminate unindexed foreign key locks and speed up star schema joins.
3. **Partitioning Advice (for 10M+ Enterprise Scales):**
   Range partitioning by `Admission_Date` (monthly or quarterly) allows partition pruning during temporal slice queries.
