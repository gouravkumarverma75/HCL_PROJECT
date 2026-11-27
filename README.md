# Patient Readmission Analysis
## 30-Day Hospital Readmission Prediction, Analysis & Business Intelligence

![Healthcare Analytics](https://img.shields.io/badge/Healthcare-Analytics-1E3A8A?style=for-the-badge&logo=shield)
![Python 3.10+](https://img.shields.io/badge/Python-3.10+-0D9488?style=for-the-badge&logo=python)
![Oracle SQL](https://img.shields.io/badge/Oracle-SQL_Developer-E11D48?style=for-the-badge&logo=oracle)
![Power BI](https://img.shields.io/badge/Power_BI-Interactive_Dashboard-D97706?style=for-the-badge&logo=powerbi)
![CMS HRRP](https://img.shields.io/badge/Standard-CMS_HRRP_Compliant-2DD4BF?style=for-the-badge)

---

## 1. Project Overview

The **Patient Readmission Analysis** project is an end-to-end, enterprise-grade healthcare data analytics solution designed to analyze inpatient hospital admission records and identify patients who experience **unplanned hospital readmissions within 30 days of discharge**.

Built according to the regulatory standards of the **Centers for Medicare & Medicaid Services (CMS) Hospital Readmissions Reduction Program (HRRP)**, this project combines:
- **Python (Pandas, NumPy, Matplotlib, Seaborn)** for automated data cleaning, clinical ICD-9 grouping, and a sequence-aware 30-day readmission engine.
- **Oracle SQL** relational database architecture featuring an optimized **Star Schema**, **SQL Self-Joins**, analytic window functions (`LEAD()`), and reusable reporting views.
- **Power BI** 4-page interactive dashboard specification, complete DAX measures library, custom healthcare theme JSON, and dimensional data assets.
- **Comprehensive Quality Governance & Testing** with 11 automated unit tests and a 32-patient manual validation audit report achieving 100% verification accuracy.

---

## 2. Business Problem & Regulatory Significance

Under Section 3025 of the Affordable Care Act, CMS penalizes hospitals with excess 30-day readmission rates by up to **3.0% of their total Medicare inpatient revenue**. Beyond financial penalties, unplanned return visits tie up scarce hospital beds, overcrowd emergency rooms, and reflect gaps in post-acute care transitions.

### Key Analytical Questions Addressed:
1. What is the baseline 30-day readmission rate across hospital inpatient admissions?
2. Which age groups and clinical diagnostic specialties carry the highest readmission risk?
3. What proportion of unique patients account for repeat hospital visits (high utilizers)?
4. How do hospital length of stay, admission channels (emergency vs elective), and medication intensity impact readmission rates?
5. How can healthcare organizations implement compliant CMS exclusion criteria (filtering out in-hospital mortality, hospice transfers, and acute care transfers)?

---

## 3. Technology Stack

| Layer | Technologies | Primary Function |
|:---|:---|:---|
| **Programming & Data Science** | Python 3.10+, Pandas, NumPy | Data cleaning, type harmonization, feature engineering, readmission algorithm. |
| **Data Visualization & EDA** | Matplotlib, Seaborn | Exploratory healthcare charts, distribution plots, publication-ready visuals. |
| **Database & Relational SQL** | Oracle SQL, SQL Developer, SQLite3 | Star schema DDL, indexing, SQL self-joins, analytic functions, views. |
| **Business Intelligence** | Power BI Desktop, DAX, Power Query | 4-page executive dashboard, interactive slicing, time intelligence. |
| **Testing & Quality Assurance** | Pytest, Tabulate | Unit testing 10 clinical edge cases, manual verification reporting. |
| **Version Control** | Git, GitHub | Reproducible project structure and portfolio documentation. |

---

## 4. Star Schema Architecture & Data Model

The analytical database follows a high-performance **Star Schema** optimized for Oracle SQL Developer and Power BI:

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

## 5. Core 30-Day Readmission Logic

### Official CMS HRRP Formula
$$\text{30-Day Readmission Rate} = \left( \frac{\text{Eligible Index Encounters with Unplanned Readmission } \le 30\text{ Days}}{\text{Total Eligible Index Encounters}} \right) \times 100$$

### Algorithmic Sequence:
1. **Patient Isolation:** Records are grouped by unique `Patient_ID` (missing patient IDs are never aggregated into a single cohort).
2. **Chronological Ordering:** Admissions are sorted ascending by `Admission_Date` and `Encounter_ID`.
3. **CMS Ineligibility Exclusions:** In-hospital mortalities (Discharge Disposition 11, 19, 20, 21) and hospice transfers (13, 14) are excluded from the index denominator.
4. **Acute Transfer Handling:** Direct transfers to another short-term acute hospital (Disposition 2 with same/next-day admission) are classified as acute transfers, not independent readmissions.
5. **Day Interval Calculation:** Day difference $= \text{Next Admission Date} - \text{Current Discharge Date}$.
6. **Boundary Assignment:** If $0 \le \text{Days} \le 30 \implies \text{Readmission\_Flag} = 1$; otherwise $0$.

---

## 6. Oracle SQL Self-Join Implementation

The core requirement of matching consecutive hospital visits within 30 days is solved via an Oracle SQL **SELF JOIN** resolving multi-admission windows:

```sql
WITH RankedSelfJoin AS (
    SELECT 
        e1.Encounter_ID                                 AS Index_Encounter_ID,
        p.Patient_ID,
        e1.Discharge_Date                               AS Index_Discharge_Date,
        e2.Encounter_ID                                 AS Readmission_Encounter_ID,
        e2.Admission_Date                               AS Readmission_Admission_Date,
        ROUND(e2.Admission_Date - e1.Discharge_Date)    AS Days_To_Readmission,
        ROW_NUMBER() OVER (
            PARTITION BY e1.Encounter_ID 
            ORDER BY e2.Admission_Date ASC, e2.Encounter_ID ASC
        ) AS Readmission_Rank
    FROM FACT_ENCOUNTERS e1
    INNER JOIN FACT_ENCOUNTERS e2
        ON  e1.Patient_Key = e2.Patient_Key
        AND e1.Encounter_ID != e2.Encounter_ID
        AND e2.Admission_Date >= e1.Discharge_Date
        AND e2.Admission_Date <= (e1.Discharge_Date + 30)
    INNER JOIN DIM_PATIENT p ON e1.Patient_Key = p.Patient_Key
    WHERE e1.Is_Eligible_Index = 1
)
SELECT * FROM RankedSelfJoin WHERE Readmission_Rank = 1;
```

---

## 7. Key Findings & Business Insights

Across **101,763 hospital encounters** and **71,515 unique patients**:
1. **Elderly Vulnerability:** Patients aged **71+ years** experience the highest readmission rate (**12.24%**) and account for **45.09% of all hospital visits** (44,795 encounters).
2. **Clinical Disease Risk:** **Diabetes** as primary diagnosis carries the highest readmission rate (**13.10%**), followed by **Injury & Poisoning** (**12.40%**) and **Circulatory Diseases** (**11.69%**).
3. **Cardiovascular Volume:** Circulatory conditions represent the largest absolute inpatient volume (**29,681 visits**, ~30% of total) generating **3,469 readmissions**.
4. **Admission Channel Impact:** Admissions entering via the **Emergency Department** return at an **11.83%** rate, compared to **9.53%** for Elective admissions.
5. **Length of Stay Correlation:** Inpatient length of stay directly correlates with readmission: short stays (1–2 days: 10.1%) vs prolonged stays (11+ days: 13.4%).
6. **High Utilizer Pareto Effect:** Just **23.45% of patients (16,772 individuals)** generated **46.21% of total hospital visits (47,020 encounters)** and virtually all repeat readmission cycles.

---

## 8. Repository Structure

```
patient-readmission-analysis/
│
├── data/
│   ├── raw/
│   │   ├── diabetic_data.csv                   # Real UCI de-identified dataset (101,766 rows)
│   │   ├── IDS_mapping.csv                     # Real code descriptions
│   │   ├── synthetic_hospital_encounters.csv   # Dedicated benchmark edge-case cohort
│   │   └── dataset_download_guide.md           # Dataset download instructions
│   ├── processed/
│   │   ├── diabetic_data_cleaned.csv           # Cleaned real dataset
│   │   ├── hospital_encounters_cleaned.csv     # Full temporal star schema dataset
│   │   ├── fact_encounters.csv                 # Fact table for Oracle/Power BI
│   │   ├── dim_patient.csv                     # Dimension table: Patients
│   │   ├── dim_date.csv                        # Dimension table: Calendar dates
│   │   ├── dim_diagnosis.csv                   # Dimension table: Diagnosis codes
│   │   └── dim_admission_type.csv              # Dimension table: Admission types
│   └── README.md
│
├── notebooks/
│   └── 01_data_cleaning_and_analysis.ipynb     # Interactive Jupyter Notebook
│
├── src/
│   ├── data_cleaning.py                        # Modular cleaning pipeline
│   ├── feature_engineering.py                  # Clinical and utilization features
│   ├── readmission_logic.py                    # Sequence-aware 30-day readmission engine
│   ├── analysis.py                             # Statistical summaries and KPI formulas
│   ├── build_processed_datasets.py             # Star schema generator script
│   ├── generate_visualizations.py              # Publication-grade chart generation
│   └── create_notebook.py                      # Jupyter notebook builder
│
├── sql/
│   ├── 01_create_tables.sql                    # DDL for FACT_ENCOUNTERS & constraints
│   ├── 02_create_dimensions.sql                # DDL for DIM tables
│   ├── 03_load_data.sql                        # Data loading techniques (Direct, Ext Table, SQLLdr)
│   ├── 04_readmission_queries.sql              # Oracle SQL Self-Join implementations
│   ├── 05_create_views.sql                     # Production views for Power BI
│   └── 06_kpi_queries.sql                      # 10 core analytical KPI queries
│
├── powerbi/
│   ├── dashboard_specification.md              # 4-page dashboard blueprint & layout
│   ├── dax_measures.md                         # Copy-paste ready DAX formulas
│   └── theme.json                              # Healthcare-inspired custom theme
│
├── reports/
│   ├── data_quality_report.md                  # Comprehensive data governance audit
│   ├── readmission_validation_report.csv       # 32-patient manual verification report
│   └── business_insights.md                    # 10 strategic findings & recommendations
│
├── docs/
│   ├── problem_statement.md                    # Clinical background & HRRP context
│   ├── kpi_definitions.md                      # Mathematical formulas & inclusion rules
│   ├── data_dictionary.md                      # Complete column and domain definitions
│   ├── readmission_methodology.md              # Algorithmic flowchart and edge cases
│   └── database_schema.md                      # Star schema design and Mermaid ERD
│
├── tests/
│   └── test_readmission_logic.py               # 11 Pytest clinical edge cases
│
├── figures/                                    # Generated high-resolution EDA figures
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 9. How to Run the Project

### 1. Clone & Set Up Environment
```bash
git clone https://github.com/your-username/patient-readmission-analysis.git
cd patient-readmission-analysis
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Data Processing & Star Schema Generation
```bash
python3 src/build_processed_datasets.py
python3 src/generate_visualizations.py
```

### 3. Run Automated Unit Tests
```bash
pytest tests/test_readmission_logic.py -v
```

### 4. Open and Run Jupyter Notebook
```bash
jupyter notebook notebooks/01_data_cleaning_and_analysis.ipynb
```

### 5. Execute Oracle SQL Scripts
Open **Oracle SQL Developer** or SQL*Plus, connect to your Oracle instance, and run scripts sequentially:
```sql
@sql/02_create_dimensions.sql
@sql/01_create_tables.sql
@sql/03_load_data.sql
@sql/04_readmission_queries.sql
@sql/05_create_views.sql
@sql/06_kpi_queries.sql
```

### 6. Build Power BI Dashboard
1. Open **Power BI Desktop**.
2. Ingest CSVs from `data/processed/` (`fact_encounters.csv` and dimension tables).
3. Import `powerbi/theme.json` via **View > Themes > Browse for themes**.
4. Copy DAX measures from `powerbi/dax_measures.md`.
5. Arrange visuals across Pages 1–4 using `powerbi/dashboard_specification.md`.

---

## 10. Project Demonstration Video Script

When recording a 5 to 7-minute portfolio presentation:
1. **Introduction (1 min):** Present problem statement, CMS HRRP regulatory context, and tech stack.
2. **Python Pipeline & Edge Case Testing (1.5 min):** Showcase `src/readmission_logic.py`, demonstrate `pytest` running 11 edge cases, and show `readmission_validation_report.csv`.
3. **Oracle SQL Star Schema & Self-Join (1.5 min):** Walk through `04_readmission_queries.sql` explaining the SQL self-join with `ROW_NUMBER()` and `LEAD()`.
4. **Power BI Dashboard Walkthrough (2 min):** Navigate Pages 1–4 (Executive Overview, Demographics, Readmission Analysis, Data Quality Audit).
5. **Business Recommendations & Wrap-up (1 min):** Highlight key recommendations (diabetic care pathways, high-utilizer navigation, geriatric support).
# HCL_project1
