# Data Dictionary
## Project: Patient Readmission Analysis – 30-Day Hospital Readmission

This data dictionary details the schemas, data types, value domains, and clinical definitions for all attributes in the raw and processed datasets.

---

## 1. FACT_ENCOUNTERS (Fact Table)

| Column Name | Data Type | Nullable | Description & Domain |
|:---|:---:|:---:|:---|
| `Encounter_ID` | NUMBER(12) | No | Primary Key. Unique numeric identifier for the hospital admission. |
| `Patient_Key` | NUMBER(10) | No | Foreign Key $\rightarrow$ `DIM_PATIENT(Patient_Key)`. Surrogate patient key. |
| `Admission_Date_Key` | NUMBER(8) | No | Foreign Key $\rightarrow$ `DIM_DATE(Date_Key)`. Integer date key (YYYYMMDD). |
| `Discharge_Date_Key` | NUMBER(8) | No | Foreign Key $\rightarrow$ `DIM_DATE(Date_Key)`. Integer date key (YYYYMMDD). |
| `Admission_Date` | DATE | No | Full calendar date of hospital admission. |
| `Discharge_Date` | DATE | No | Full calendar date of hospital discharge. Must be $\ge$ `Admission_Date`. |
| `Diagnosis_Key` | NUMBER(10) | No | Foreign Key $\rightarrow$ `DIM_DIAGNOSIS(Diagnosis_Key)`. |
| `Admission_Type_Key` | NUMBER(5) | No | Foreign Key $\rightarrow$ `DIM_ADMISSION_TYPE(Admission_Type_Key)`. (1=Emergency, 2=Urgent, 3=Elective, etc.) |
| `Length_Of_Stay` | NUMBER(4) | No | Duration of inpatient stay in whole days ($1 \dots 14$). |
| `Readmission_Flag` | NUMBER(1) | No | Target indicator: `1` if readmitted within 30 days of discharge; `0` otherwise. |
| `Is_Eligible_Index` | NUMBER(1) | No | CMS eligibility flag: `1` if eligible index encounter; `0` if expired, hospice, or transfer. |
| `Days_To_Next_Admission`| NUMBER(5) | Yes | Calculated elapsed days from discharge to next admission ($0 \dots N$). |
| `Readmission_Category` | VARCHAR2(50) | No | Categorical outcome: `Readmitted <= 30 Days`, `Readmitted > 30 Days`, `No Readmission`, `Ineligible / Expired`, `Hospital Transfer`. |
| `Num_Medications` | NUMBER(4) | Yes | Count of distinct medications administered during hospitalization ($1 \dots 81$). |
| `Num_Lab_Procedures` | NUMBER(4) | Yes | Count of distinct laboratory tests performed ($1 \dots 132$). |
| `Num_Procedures` | NUMBER(4) | Yes | Count of clinical procedures performed ($0 \dots 6$). |

---

## 2. DIM_PATIENT (Patient Demographics)

| Column Name | Data Type | Nullable | Description & Domain |
|:---|:---:|:---:|:---|
| `Patient_Key` | NUMBER(10) | No | Primary Key. Surrogate unique identifier. |
| `Patient_ID` | VARCHAR2(30) | No | De-identified patient identifier (e.g., `PT_000001`). |
| `Age` | NUMBER(3) | Yes | Approximate patient age in years (midpoint of age bracket). |
| `Age_Group` | VARCHAR2(20) | No | Standardized age cohort: `0-30`, `31-50`, `51-70`, `71+`. |
| `Gender` | VARCHAR2(20) | No | Patient biological sex: `Female`, `Male`. |
| `Race` | VARCHAR2(50) | Yes | Race/Ethnicity: `Caucasian`, `AfricanAmerican`, `Hispanic`, `Asian`, `Other/Unknown`. |

---

## 3. DIM_DATE (Calendar Dimension)

| Column Name | Data Type | Nullable | Description & Domain |
|:---|:---:|:---:|:---|
| `Date_Key` | NUMBER(8) | No | Primary Key. Numeric format `YYYYMMDD`. |
| `Full_Date` | DATE | No | Standard SQL date representation. |
| `Day` | NUMBER(2) | No | Calendar day of month ($1 \dots 31$). |
| `Month` | NUMBER(2) | No | Calendar month ($1 \dots 12$). |
| `Month_Name` | VARCHAR2(20) | No | Full English month name (`January` $\dots$ `December`). |
| `Quarter` | NUMBER(1) | No | Fiscal / calendar quarter ($1 \dots 4$). |
| `Year` | NUMBER(4) | No | Calendar year ($1999 \dots 2008$). |

---

## 4. DIM_DIAGNOSIS (Clinical Diagnostic Mapping)

| Column Name | Data Type | Nullable | Description & Domain |
|:---|:---:|:---:|:---|
| `Diagnosis_Key` | NUMBER(10) | No | Primary Key. Surrogate diagnosis identifier. |
| `Primary_Diagnosis` | VARCHAR2(100) | No | Primary clinical diagnostic specialty category (ICD-9 grouped). |
| `Secondary_Diagnosis` | VARCHAR2(100) | Yes | Secondary clinical diagnosis category. |

### ICD-9 Clinical Categorization Mapping Reference
- **Circulatory:** ICD-9 `390–459`, `785` (Heart failure, ischemic heart disease, hypertension).
- **Respiratory:** ICD-9 `460–519`, `786` (Pneumonia, COPD, asthma).
- **Digestive:** ICD-9 `520–579`, `787` (Gastrointestinal bleeding, bowel obstruction).
- **Diabetes:** ICD-9 `250.xx` (Type 1 and Type 2 diabetes with ketoacidosis, hyperosmolarity, neuropathy).
- **Injury & Poisoning:** ICD-9 `800–999` (Fractures, trauma, adverse drug reactions).
- **Musculoskeletal:** ICD-9 `710–739` (Osteoarthritis, joint derangement).
- **Genitourinary:** ICD-9 `580–629`, `788` (Acute kidney failure, UTI).
- **Neoplasms:** ICD-9 `140–239` (Malignant and benign neoplasms).
- **Other:** All remaining ICD-9 codes, V-codes, and E-codes.

---

## 5. DIM_ADMISSION_TYPE (Admission Channels)

| Column Name | Data Type | Nullable | Description & Domain |
|:---|:---:|:---:|:---|
| `Admission_Type_Key` | NUMBER(5) | No | Primary Key. Corresponds to `admission_type_id`. |
| `Admission_Type` | VARCHAR2(100) | No | `Emergency`, `Urgent`, `Elective`, `Newborn`, `Trauma Center`, `Not Available`. |
