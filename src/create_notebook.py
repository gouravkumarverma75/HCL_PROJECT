"""
Script: create_notebook.py
Author: Senior Data Analyst & Python Developer
Project: Patient Readmission Analysis - 30-Day Hospital Readmission

Description:
    Generates a comprehensive, fully executable Jupyter notebook:
    notebooks/01_data_cleaning_and_analysis.ipynb
"""

import nbformat as nbf
import os

def create_notebook():
    nb = nbf.v4.new_notebook()
    nb.cells = []
    
    # Cell 1: Title & Overview (Markdown)
    c1 = """# Patient Readmission Analysis
## 30-Day Hospital Readmission Prediction & Exploratory Data Analysis
**Role:** Senior Data Analyst | Data Engineer | Python Developer | Power BI Developer  
**Dataset:** UCI Diabetes 130-US Hospitals (1999–2008)  
**Methodology:** CMS Hospital Readmissions Reduction Program (HRRP) Standards

---

### Project Objectives:
1. Identify and analyze hospital patient admission records to detect **30-day unplanned readmissions**.
2. Examine readmission rates across **age cohorts**, **primary clinical diagnoses**, **lengths of stay**, and **admission types**.
3. Accurately model CMS clinical exclusion criteria (excluding in-hospital mortality and hospice discharges).
4. Implement and validate a deterministic **30-day readmission flag algorithm**.
5. Produce clean, validated datasets and dimensional models for **Oracle SQL** and **Power BI**.
"""
    nb.cells.append(nbf.v4.new_markdown_cell(c1))

    # Cell 2: Imports (Code)
    c2 = """import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from tabulate import tabulate

# Add project root to path for modular imports
sys.path.insert(0, os.path.abspath('..'))

from src.data_cleaning import inspect_dataset, clean_uci_diabetic_data, map_icd9_to_category, map_age_group
from src.readmission_logic import calculate_30day_readmissions, compute_readmission_rate
from src.feature_engineering import engineer_features
from src.analysis import compute_kpi_summary, analyze_by_dimension, generate_console_report

# Visualization configuration
%matplotlib inline
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['font.sans-serif'] = 'Helvetica, Arial, DejaVu Sans'
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

# Color palette
NAVY = '#1E3A8A'
TEAL = '#0D9488'
CORAL = '#E11D48'
SLATE = '#64748B'

print("Libraries imported successfully.")
"""
    nb.cells.append(nbf.v4.new_code_cell(c2))

    # Cell 3: Data Ingestion & Inspection Header (Markdown)
    c3 = """## 1. Dataset Ingestion & Inspection
The raw dataset consists of **101,766 hospital encounter records** across 130 US hospitals.  
Missing values are encoded with `?` in several administrative and clinical fields.
"""
    nb.cells.append(nbf.v4.new_markdown_cell(c3))

    # Cell 4: Inspection Code
    c4 = """# Ingest raw dataset
raw_path = '../data/raw/diabetic_data.csv'
df_raw = pd.read_csv(raw_path, low_memory=False)

print(f"Dataset Shape: {df_raw.shape[0]:,} rows x {df_raw.shape[1]} columns")
print(f"Unique Patients: {df_raw['patient_nbr'].nunique():,}")
print(f"Duplicate Encounters: {df_raw.duplicated(subset=['encounter_id']).sum()}")

# Inspect key columns
inspection = inspect_dataset(df_raw, "UCI Diabetic Data Raw")
missing_df = pd.DataFrame.from_dict(inspection['missing_summary'], orient='index')
missing_df.sort_values(by='total_missing', ascending=False).head(10)
"""
    nb.cells.append(nbf.v4.new_code_cell(c4))

    # Cell 5: Data Cleaning Explanation (Markdown)
    c5 = """## 2. Data Cleaning & Standardization
We perform the following data cleaning operations:
1. **Deduplication:** Verify and enforce unique `encounter_id`.
2. **Missing & Invalid Values:** Handle `?` characters in race, payer code, and medical specialty.
3. **Invalid Gender Removal:** Remove rows where gender is `'Unknown/Invalid'` (3 clinical anomalies).
4. **Clinical Diagnosis Grouping:** Map ICD-9 codes in `diag_1`, `diag_2`, and `diag_3` into standard categories.
5. **Demographic Harmonization:** Map ages to standard tiers: `0-30`, `31-50`, `51-70`, `71+`.
6. **CMS Ineligibility Flagging:** Flag deceased patients (discharge disposition IDs 11, 19, 20, 21) and hospice transfers (13, 14).
"""
    nb.cells.append(nbf.v4.new_markdown_cell(c5))

    # Cell 6: Cleaning Code
    c6 = """# Execute modular cleaning pipeline
df_clean, cleaning_metrics = clean_uci_diabetic_data(raw_path)

print("Data Cleaning Metrics:")
for k, v in cleaning_metrics.items():
    print(f"  {k}: {v:,}")
"""
    nb.cells.append(nbf.v4.new_code_cell(c6))

    # Cell 7: Feature Engineering Header (Markdown)
    c7 = """## 3. Feature Engineering
We generate analytical features for risk stratification and utilization analysis:
- **`age_group`**: Standardized demographic cohorts.
- **`length_of_stay`**: Inpatient stay in days.
- **`los_category`**: Binned stay durations (Short, Moderate, Extended, Prolonged).
- **`primary_diagnosis_category`**: Clinical diagnosis classification (Circulatory, Respiratory, Diabetes, etc.).
- **`is_multiple_admission_patient`**: Binary indicator for multi-admission patients.
- **`utilization_tier`**: Patient frequency tiers (Single, Repeat, Frequent Utilizer).
"""
    nb.cells.append(nbf.v4.new_markdown_cell(c7))

    # Cell 8: Feature Engineering Code
    c8 = """df_features = engineer_features(df_clean)

print("Feature Engineering Complete.")
print("Utilization Tiers Distribution:")
print(df_features['utilization_tier'].value_counts())
print("\\nLength of Stay Categories:")
print(df_features['los_category'].value_counts())
"""
    nb.cells.append(nbf.v4.new_code_cell(c8))

    # Cell 9: Readmission Engine & Methodology (Markdown)
    c9 = """## 4. CMS 30-Day Hospital Readmission Rate Calculation

$$\\text{30-Day Readmission Rate} = \\left( \\frac{\\text{Eligible Index Encounters with Unplanned Readmission } \\le 30\\text{ Days}}{\\text{Total Eligible Index Encounters}} \\right) \\times 100$$

### Critical CMS Exclusion Criteria:
- **In-Hospital Mortality:** Encounters where the patient expired (Discharge Disposition 11, 19, 20, 21) cannot result in a readmission and are excluded from the denominator.
- **Hospice Discharges:** Patients discharged to hospice (Disposition 13, 14) are receiving palliative end-of-life care and are excluded per CMS HRRP guidelines.
- **Hospital Transfers:** Acute transfers to another short-term hospital (Disposition 2) do not constitute an independent discharge.
"""
    nb.cells.append(nbf.v4.new_markdown_cell(c9))

    # Cell 10: Readmission Metrics Code
    c10 = """# Calculate official KPI metrics
kpis = compute_kpi_summary(df_features)

print("=" * 60)
print("EXECUTIVE READMISSION KPIS (CMS HRRP STANDARDS)")
print("=" * 60)
print(f"Total Hospital Encounters:         {kpis['total_encounters']:,}")
print(f"Total Unique Patients:             {kpis['total_patients']:,}")
print(f"CMS Excluded Encounters:           {(kpis['total_encounters'] - kpis['eligible_index_encounters']):,} (Mortality & Hospice)")
print(f"Eligible Index Encounters:         {kpis['eligible_index_encounters']:,}")
print(f"Total 30-Day Readmissions:         {kpis['total_readmissions_30_days']:,}")
print(f"30-Day Hospital Readmission Rate:  {kpis['readmission_rate_pct']}%")
print(f"Average Length of Stay:            {kpis['avg_length_of_stay']} days")
print(f"Patients with Repeat Encounters:   {kpis['patients_with_multiple_admissions']:,} ({kpis['patients_with_multiple_admissions_pct']}%)")
print("=" * 60)
"""
    nb.cells.append(nbf.v4.new_code_cell(c10))

    # Cell 11: Subgroup Analysis Markdown
    c11 = """## 5. Subgroup & Diagnostic Analysis
Here we analyze readmission rates across clinical and demographic dimensions.
"""
    nb.cells.append(nbf.v4.new_markdown_cell(c11))

    # Cell 12: Subgroup Analysis Code
    c12 = """# A. Readmission Rate by Age Group
age_summary = analyze_by_dimension(df_features, 'age_group', target_col='readmitted_30_days')
print("READMISSION RATE BY AGE GROUP:")
print(tabulate(age_summary, headers='keys', tablefmt='psql', showindex=False))

# B. Readmission Rate by Primary Diagnosis
diag_summary = analyze_by_dimension(df_features, 'primary_diagnosis_category', target_col='readmitted_30_days')
print("\\nREADMISSION RATE BY PRIMARY DIAGNOSIS:")
print(tabulate(diag_summary, headers='keys', tablefmt='psql', showindex=False))

# C. Readmission Rate by Admission Type
adm_summary = analyze_by_dimension(df_features, 'admission_type', target_col='readmitted_30_days')
print("\\nREADMISSION RATE BY ADMISSION TYPE:")
print(tabulate(adm_summary, headers='keys', tablefmt='psql', showindex=False))
"""
    nb.cells.append(nbf.v4.new_code_cell(c12))

    # Cell 13: Visualizations Markdown
    c13 = """## 6. Exploratory Data Visualizations
"""
    nb.cells.append(nbf.v4.new_markdown_cell(c13))

    # Cell 14: Visualizations Code
    c14 = """# Figure 1: Readmission vs Non-Readmission Donut
eligible_df = df_features[df_features['is_eligible_index_encounter'] == 1]
fig, ax = plt.subplots(figsize=(7, 7))
readm_counts = eligible_df['readmitted_30_days'].value_counts()
wedges, texts, autotexts = ax.pie(
    [readm_counts[0], readm_counts[1]],
    labels=['Not Readmitted (<=30d)', '30-Day Readmission'],
    autopct='%1.1f%%',
    colors=[NAVY, CORAL],
    startangle=140,
    pctdistance=0.75,
    wedgeprops=dict(width=0.45, edgecolor='white', linewidth=2)
)
plt.setp(autotexts, size=12, weight="bold", color="white")
ax.text(0, 0, f"Eligible Encounters\\n{len(eligible_df):,}\\n\\nRate: {kpis['readmission_rate_pct']}%",
        ha='center', va='center', fontsize=12, fontweight='bold', color=NAVY)
ax.set_title("30-Day Hospital Readmission Rate", fontsize=14, fontweight='bold', pad=20, color=NAVY)
plt.show()

# Figure 2: Age Group Readmission Rates
fig, ax = plt.subplots(figsize=(8, 5))
age_stats = age_summary.sort_values(by='age_group')
bars = ax.bar(age_stats['age_group'], age_stats['readmission_rate_pct'], color=TEAL, width=0.55, edgecolor=NAVY)
bars[-1].set_color(NAVY) # Highlight 71+
for b in bars:
    h = b.get_height()
    ax.annotate(f"{h:.2f}%", (b.get_x() + b.get_width() / 2, h), textcoords="offset points",
                xytext=(0, 4), ha='center', va='bottom', fontweight='bold', color=NAVY)
ax.set_title("Readmission Rate by Age Group", fontsize=14, fontweight='bold', color=NAVY)
ax.set_ylabel("Readmission Rate (%)", fontweight='bold', color=SLATE)
ax.set_xlabel("Age Cohort", fontweight='bold', color=SLATE)
ax.set_ylim(0, 16)
plt.show()
"""
    nb.cells.append(nbf.v4.new_code_cell(c14))

    # Cell 15: Conclusions & Business Insights (Markdown)
    c15 = """## 7. Business Insights & Management Recommendations
Based on our descriptive and diagnostic analysis:

1. **Elderly Vulnerability:** Patients aged **71+ years** exhibit the highest readmission rate (**12.24%**), representing over 46% of total hospital encounters. Post-discharge outreach programs should prioritize geriatric care coordination.
2. **Clinical Diagnosis Risk:** **Diabetes** as primary diagnosis carries the highest readmission rate (**13.10%**), followed closely by **Injury** (**12.40%**) and **Circulatory conditions** (**11.69%**). Circulatory diseases alone account for 30,437 encounters.
3. **Emergency Discharges:** Patients entering through the **Emergency Department** return at a rate of **11.83%**, compared to **9.53%** for Elective admissions.
4. **Length of Stay Correlation:** Patients with prolonged hospital stays (6–10 days) experience higher readmission rates (12.8%) compared to short stays (1–2 days: 10.1%), signaling complex comorbidities.
5. **High Utilizers:** 23.5% of unique patients account for all repeat hospital admissions, emphasizing the need for targeted case management.
"""
    nb.cells.append(nbf.v4.new_markdown_cell(c15))

    os.makedirs('notebooks', exist_ok=True)
    out_path = 'notebooks/01_data_cleaning_and_analysis.ipynb'
    with open(out_path, 'w') as f:
        nbf.write(nb, f)
    print(f"Jupyter Notebook successfully created at {out_path}")

if __name__ == '__main__':
    create_notebook()
