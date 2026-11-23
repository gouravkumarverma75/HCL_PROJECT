"""
Module: analysis.py
Author: Senior Data Analyst & Data Engineer
Project: Patient Readmission Analysis - 30-Day Hospital Readmission

Description:
    Conducts descriptive and diagnostic healthcare analytics on cleaned encounter data.
    Computes key performance indicators (KPIs), subgroup breakdowns, and statistical
    summaries with strict healthcare denominator standards.
"""

import os
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from tabulate import tabulate


def compute_kpi_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Computes executive KPI metrics for the hospital readmission dashboard.

    KPIs:
        - Total Patients
        - Total Encounters
        - Total Eligible Index Encounters
        - Total 30-Day Readmissions
        - 30-Day Readmission Rate (%)
        - Average Length of Stay (Days)
        - Multi-admission Patient Count & %

    Args:
        df: Cleaned and flag-calculated encounter DataFrame.

    Returns:
        Dictionary of KPIs.
    """
    patient_col = 'patient_id' if 'patient_id' in df.columns else 'patient_nbr'
    total_patients = int(df[patient_col].nunique())
    total_encounters = len(df)
    
    # Eligibility
    if 'is_eligible_index_encounter' in df.columns:
        eligible_mask = df['is_eligible_index_encounter'] == 1
    else:
        eligible_mask = pd.Series(True, index=df.index)
        
    eligible_encounters = int(eligible_mask.sum())
    
    # 30-day readmissions
    if 'readmission_30_days' in df.columns:
        readmissions_30 = int((eligible_mask & (df['readmission_30_days'] == 1)).sum())
    elif 'readmitted_30_days' in df.columns:
        readmissions_30 = int((eligible_mask & (df['readmitted_30_days'] == 1)).sum())
    else:
        readmissions_30 = 0
        
    readmission_rate = round((readmissions_30 / eligible_encounters * 100), 2) if eligible_encounters > 0 else 0.0
    
    # Length of Stay
    los_col = 'length_of_stay' if 'length_of_stay' in df.columns else 'time_in_hospital'
    avg_los = round(float(df[los_col].mean()), 2)
    median_los = round(float(df[los_col].median()), 2)
    
    # Patients with multiple admissions
    patient_counts = df[patient_col].value_counts()
    multi_patients = int((patient_counts > 1).sum())
    multi_patients_pct = round((multi_patients / total_patients * 100), 2) if total_patients > 0 else 0.0
    
    return {
        'total_patients': total_patients,
        'total_encounters': total_encounters,
        'eligible_index_encounters': eligible_encounters,
        'total_readmissions_30_days': readmissions_30,
        'readmission_rate_pct': readmission_rate,
        'avg_length_of_stay': avg_los,
        'median_length_of_stay': median_los,
        'patients_with_multiple_admissions': multi_patients,
        'patients_with_multiple_admissions_pct': multi_patients_pct
    }


def analyze_by_dimension(
    df: pd.DataFrame,
    dimension_col: str,
    target_col: str = 'readmission_30_days',
    eligible_only: bool = True
) -> pd.DataFrame:
    """
    Computes volume, readmissions, and readmission rate partitioned by a categorical dimension.

    Args:
        df: Input DataFrame.
        dimension_col: Categorical column (e.g. 'age_group', 'primary_diagnosis_category').
        target_col: Binary 30-day readmission column.
        eligible_only: Whether to restrict denominator to eligible index encounters.

    Returns:
        Formatted summary DataFrame sorted by readmission rate descending.
    """
    data = df.copy()
    if target_col not in data.columns:
        for candidate in ['readmitted_30_days', 'readmission_flag', 'readmission_30_days']:
            if candidate in data.columns:
                target_col = candidate
                break

    if eligible_only and 'is_eligible_index_encounter' in data.columns:
        data = data[data['is_eligible_index_encounter'] == 1]
        
    summary = data.groupby(dimension_col).agg(
        total_encounters=(dimension_col, 'count'),
        readmissions_30=(target_col, lambda s: int((s == 1).sum())),
        readmission_rate_pct=(target_col, lambda s: round((s == 1).mean() * 100, 2)),
        avg_los=('length_of_stay', 'mean')
    ).reset_index()
    
    summary['avg_los'] = summary['avg_los'].round(2)
    summary['percent_of_total_encounters'] = (
        summary['total_encounters'] / summary['total_encounters'].sum() * 100
    ).round(2)
    
    return summary.sort_values(by='readmission_rate_pct', ascending=False)


def generate_console_report(df: pd.DataFrame, title: str = "Hospital Readmission Analytics Report") -> str:
    """
    Generates an executive ASCII report summarizing key findings.
    """
    kpis = compute_kpi_summary(df)
    
    out = []
    out.append("=" * 70)
    out.append(f" {title.upper()} ")
    out.append("=" * 70)
    out.append(f" Total Unique Patients:              {kpis['total_patients']:,}")
    out.append(f" Total Hospital Encounters:          {kpis['total_encounters']:,}")
    out.append(f" Eligible Index Encounters:          {kpis['eligible_index_encounters']:,}")
    out.append(f" 30-Day Readmissions:                {kpis['total_readmissions_30_days']:,}")
    out.append(f" 30-Day Readmission Rate:            {kpis['readmission_rate_pct']}%")
    out.append(f" Average Length of Stay:             {kpis['avg_length_of_stay']} days")
    out.append(f" Patients with Multiple Encounters:  {kpis['patients_with_multiple_admissions']:,} ({kpis['patients_with_multiple_admissions_pct']}%)")
    out.append("-" * 70)
    
    # Age Group Breakdown
    if 'age_group' in df.columns:
        out.append("\n[READMISSION RATE BY AGE GROUP]")
        age_df = analyze_by_dimension(df, 'age_group')
        out.append(tabulate(age_df, headers='keys', tablefmt='psql', showindex=False))
        
    # Diagnosis Category Breakdown
    diag_col = 'primary_diagnosis_category' if 'primary_diagnosis_category' in df.columns else 'primary_diagnosis'
    if diag_col in df.columns:
        out.append("\n[READMISSION RATE BY PRIMARY DIAGNOSIS]")
        diag_df = analyze_by_dimension(df, diag_col)
        out.append(tabulate(diag_df, headers='keys', tablefmt='psql', showindex=False))
        
    out.append("=" * 70)
    return "\n".join(out)


if __name__ == '__main__':
    data_path = 'data/processed/diabetic_data_cleaned.csv'
    if os.path.exists(data_path):
        print(f"Loading cleaned data from {data_path}...")
        df_proc = pd.read_csv(data_path, low_memory=False)
        report = generate_console_report(df_proc, "30-Day Patient Readmission Analysis")
        print(report)
    else:
        print("Cleaned dataset not found. Run python3 src/build_processed_datasets.py first.")

