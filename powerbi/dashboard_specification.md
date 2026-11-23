# Power BI Dashboard Specification
## Dashboard Name: Patient Readmission Analytics Dashboard
**Designed For:** Healthcare Executives, Chief Medical Officers, Hospital Administrators, and Quality Committees  
**Color Theme:** Clean Modern Healthcare Palette (Dark Navy `#1E3A8A`, Teal `#0D9488`, Rose Alert `#E11D48`, Pure White `#FFFFFF`, Slate `#64748B`)  
**Canvas Dimensions:** 16:9 Standard Widescreen (1280 x 720 px)

---

## Global Slicers & Filter Pane
Placed in a standardized top navigation bar across all report pages:
1. **Age Group Slicer** (`DIM_PATIENT[Age_Group]`): Dropdown / Tile (`0-30`, `31-50`, `51-70`, `71+`).
2. **Gender Slicer** (`DIM_PATIENT[Gender]`): Horizontal buttons (`Female`, `Male`).
3. **Primary Diagnosis Slicer** (`DIM_DIAGNOSIS[Primary_Diagnosis]`): Multi-select dropdown.
4. **Admission Type Slicer** (`DIM_ADMISSION_TYPE[Admission_Type]`): Multi-select dropdown (`Emergency`, `Urgent`, `Elective`).
5. **Admission Year/Month Slicer** (`DIM_DATE[Year_Month]`): Slider / Date Hierarchy.
6. **Readmission Status Slicer** (`FACT_ENCOUNTERS[Readmission_Category]`): Dropdown.

---

## PAGE 1: EXECUTIVE OVERVIEW
*Objective: Provide clinical leadership with instantaneous visibility into hospital readmission KPIs, overall rates, longitudinal trajectories, and specialty drivers.*

### Layout Grid:
- **Top Row (Y: 60px, H: 90px): 5 KPI Scorecards**
  1. **Total Patients:** Value: `[Total Patients]` | Subtitle: "Unique Individuals"
  2. **Total Encounters:** Value: `[Total Encounters]` | Subtitle: "Inpatient Admissions"
  3. **Total 30-Day Readmissions:** Value: `[Total 30-Day Readmissions]` | Subtitle: "Returned <= 30 Days" | Color: `#E11D48`
  4. **30-Day Readmission Rate:** Value: `[30-Day Readmission Rate]` | Subtitle: "CMS Benchmark" | Color: `#1E3A8A`
  5. **Average Length of Stay:** Value: `[Average Length of Stay]` | Subtitle: "Days Inpatient" | Color: `#0D9488`

- **Middle Row Left (X: 20px, Y: 170px, W: 380px, H: 260px): Donut Chart**
  - **Title:** "30-Day Readmission vs Non-Readmission"
  - **Legend:** Readmission Category (Not Readmitted vs Readmitted <= 30 Days)
  - **Values:** `[Eligible Index Encounters]`
  - **Colors:** Non-Readmitted (`#1E3A8A`), Readmitted (`#E11D48`)
  - **Center Metric:** Readmission Rate (`11.4%` / `8.2%`)

- **Middle Row Right (X: 420px, Y: 170px, W: 840px, H: 260px): Longitudinal Trend Line Chart**
  - **Title:** "Monthly 30-Day Readmission Rate Trend"
  - **X-Axis:** `DIM_DATE[Year_Month]` (Continuous timeline)
  - **Y-Axis:** `[30-Day Readmission Rate]`, `[Readmission Rate 6M Rolling Avg]`
  - **Line Colors:** Monthly Rate (`#1E3A8A`), Rolling 6M Average (`#E11D48` dashed)

- **Bottom Row Left (X: 20px, Y: 450px, W: 400px, H: 250px): Clustered Bar Chart**
  - **Title:** "30-Day Readmission Rate by Age Group"
  - **Y-Axis:** `DIM_PATIENT[Age_Group]`
  - **X-Axis:** `[30-Day Readmission Rate]`
  - **Data Labels:** ON (`12.24%`, `10.62%`, etc.)
  - **Color:** `#0D9488` with `#1E3A8A` highlighting `71+`

- **Bottom Row Middle (X: 440px, Y: 450px, W: 480px, H: 250px): Horizontal Bar Chart**
  - **Title:** "Top Diagnoses by Readmission Rate"
  - **Y-Axis:** `DIM_DIAGNOSIS[Primary_Diagnosis]`
  - **X-Axis:** `[30-Day Readmission Rate]`
  - **Sort:** Descending by Rate (Diabetes: `13.10%`, Injury: `12.40%`, Circulatory: `11.69%`)

- **Bottom Row Right (X: 940px, Y: 450px, W: 320px, H: 250px): Donut / Stacked Column**
  - **Title:** "Admission Type Distribution"
  - **Legend:** `DIM_ADMISSION_TYPE[Admission_Type]`
  - **Values:** `[Total Encounters]`

---

## PAGE 2: PATIENT DEMOGRAPHICS
*Objective: Uncover demographic disparities, age-stratified risks, and clinical specialty distributions.*

### Visualizations:
1. **Readmission Rate by Age Cohort (Bar Chart):**
   - Axis: `0-30`, `31-50`, `51-70`, `71+`.
   - Tooltip: Total encounters, readmissions, average LOS.
2. **Readmission Rate by Gender (100% Stacked Bar):**
   - Axis: `Female`, `Male`.
   - Metrics: Readmission % and encounter share.
3. **Readmission Rate by Race / Ethnicity (Horizontal Bar):**
   - Axis: `Caucasian`, `AfricanAmerican`, `Hispanic`, `Asian`, `Other`.
4. **Patient Population Pyramid / Age Distribution (Histogram / Area Chart):**
   - Displays distribution of patient volume across age brackets.
5. **Cross-Tab Matrix (Age Group x Primary Diagnosis):**
   - Rows: `Age_Group` | Columns: `Primary_Diagnosis` | Values: `[30-Day Readmission Rate]`.
   - Conditional Formatting: Color scale from soft green to deep red.

---

## PAGE 3: READMISSION ANALYSIS
*Objective: Diagnostic deep-dive into drivers of unplanned return visits, length of stay, and repeat utilization.*

### Visualizations:
1. **Multi-Admission Patient Cohort Breakdown (Treemap / Donut):**
   - Categories: `Single Encounter`, `Repeat (2-3 Visits)`, `Frequent Utilizer (4+ Visits)`.
   - Shows volume of patients vs volume of encounters generated.
2. **Readmission Rate by Inpatient Length of Stay (Scatter / Column):**
   - X-Axis: `Length_Of_Stay` (1 to 14 days).
   - Y-Axis: `[30-Day Readmission Rate]`.
   - Secondary Line: Total encounter volume.
3. **Readmission Rate by Admission Channel (Grouped Column):**
   - Comparison of `Emergency` vs `Urgent` vs `Elective` readmission rates and LOS.
4. **Polypharmacy Risk Impact (Bar Chart):**
   - Compares readmission rate for patients taking $<15$ medications vs $\ge 15$ medications.
5. **Top 10 High-Risk Clinical Subgroups (Table with Data Bars):**
   - Primary Diagnosis + Secondary Diagnosis combinations ranked by readmissions.

---

## PAGE 4: DATA QUALITY AND VALIDATION
*Objective: Audit data integrity, CMS exclusion accuracy, and reconciliation between Python, SQL, and Power BI.*

### Visualizations:
1. **Data Health & Governance Audit Card Grid:**
   - Total Raw Records (`101,766`)
   - Deduplicated Cleaned Records (`101,763`)
   - CMS Excluded In-Hospital Mortality (`1,652`)
   - CMS Excluded Hospice Discharges (`771`)
   - Valid Evaluated Index Encounters (`99,340`)
2. **Missing Values Diagnostic Summary (Horizontal Bar Chart):**
   - Visualizing missing rates in raw fields (`Weight: 96.9%`, `Medical Specialty: 49.1%`, `Payer Code: 39.6%`, `Race: 2.2%`).
3. **20-Patient Manual Validation Matrix (Table Visual):**
   - Columns: `Patient_ID`, `Encounter_ID`, `Discharge_Date`, `Next_Admission_Date`, `Days_Diff`, `Expected_Flag`, `Actual_Flag`, `Validation_Result`.
   - Direct link to `reports/readmission_validation_report.csv`.
4. **Cross-Platform Reconciliation Scorecard:**
   - Validates that Python, Oracle SQL, and Power BI DAX formulas compute matching figures.

---

## Step-by-Step PBIX Build Guide (5-Minute Setup)
1. **Open Power BI Desktop**.
2. **Load Data**:
   - Click **Get Data** $\rightarrow$ **Text/CSV**.
   - Select `data/processed/fact_encounters.csv`.
   - Select `data/processed/dim_patient.csv`.
   - Select `data/processed/dim_date.csv`.
   - Select `data/processed/dim_diagnosis.csv`.
   - Select `data/processed/dim_admission_type.csv`.
3. **Verify Relationships** in Model View:
   - Connect keys as specified in `dax_measures.md`.
4. **Apply Theme**:
   - Go to **View** ribbon $\rightarrow$ **Themes dropdown** $\rightarrow$ **Browse for themes** $\rightarrow$ Select `powerbi/theme.json`.
5. **Add DAX Measures**:
   - Create a new measure table `_Measures` and paste DAX formulas from `powerbi/dax_measures.md`.
6. **Assemble Visuals**:
   - Follow the layout grid above for Pages 1 through 4.
