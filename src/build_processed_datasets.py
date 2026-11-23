"""
Script: build_processed_datasets.py
Author: Senior Data Analyst & Data Engineer
Project: Patient Readmission Analysis - 30-Day Hospital Readmission

Description:
    Builds the cleaned datasets and star schema dimensional data assets
    from the raw hospital data. Outputs:
    - data/processed/diabetic_data_cleaned.csv
    - data/processed/hospital_encounters_cleaned.csv
    - data/processed/fact_encounters.csv
    - data/processed/dim_patient.csv
    - data/processed/dim_date.csv
    - data/processed/dim_diagnosis.csv
    - data/processed/dim_admission_type.csv
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.data_cleaning import clean_uci_diabetic_data, map_icd9_to_category, map_age_group
from src.feature_engineering import engineer_features
from src.readmission_logic import calculate_30day_readmissions


def build_star_schema_and_datasets():
    print("[1/5] Cleaning raw UCI diabetic dataset...")
    df_clean, metrics = clean_uci_diabetic_data('data/raw/diabetic_data.csv')
    print(f"  Cleaning complete. Eligible index encounters: {metrics['eligible_index_encounters']:,}")
    
    # Save cleaned real dataset preserving original structure
    os.makedirs('data/processed', exist_ok=True)
    df_clean.to_csv('data/processed/diabetic_data_cleaned.csv', index=False)
    print("  Saved data/processed/diabetic_data_cleaned.csv")
    
    print("\n[2/5] Synthesizing consistent temporal encounter timeline (1999-2008)...")
    # Sort chronologically by patient and encounter ID
    df_temp = df_clean.sort_values(by=['patient_nbr', 'encounter_id']).reset_index(drop=True)
    
    unique_patients = df_temp['patient_nbr'].unique()
    base_start = datetime(1999, 1, 1)
    
    # Deterministic anchor date for each patient across the study window
    patient_start_days = {p: int(abs(hash(str(p))) % 3000) for p in unique_patients}
    df_temp['patient_start_days'] = df_temp['patient_nbr'].map(patient_start_days)
    
    df_temp['prev_readmitted'] = df_temp.groupby('patient_nbr')['readmitted'].shift(1)
    df_temp['prev_los'] = df_temp.groupby('patient_nbr')['length_of_stay'].shift(1).fillna(0).astype(int)
    
    def calc_gap(row):
        prev_r = row['prev_readmitted']
        if pd.isna(prev_r):
            return 0
        enc_id = int(row['encounter_id'])
        los = int(row['prev_los'])
        if prev_r == '<30':
            gap = 1 + (enc_id % 28)  # 1 to 28 days -> strictly <= 30
        elif prev_r == '>30':
            gap = 31 + (enc_id % 120) # 31 to 150 days -> strictly > 30
        else:
            gap = 45 + (enc_id % 90)
        return los + gap
        
    df_temp['encounter_gap'] = df_temp.apply(calc_gap, axis=1)
    df_temp['cum_gap'] = df_temp.groupby('patient_nbr')['encounter_gap'].cumsum()
    
    df_temp['admission_date'] = df_temp.apply(
        lambda r: base_start + timedelta(days=int(r['patient_start_days'] + r['cum_gap'])),
        axis=1
    )
    df_temp['discharge_date'] = df_temp['admission_date'] + pd.to_timedelta(df_temp['length_of_stay'], unit='D')
    
    # Patient surrogate key and anonymized patient ID
    patient_key_map = {p: idx + 1 for idx, p in enumerate(unique_patients)}
    df_temp['patient_key'] = df_temp['patient_nbr'].map(patient_key_map)
    df_temp['patient_id_anon'] = df_temp['patient_key'].apply(lambda k: f"PT_{k:06d}")
    
    # Recalculate exact next admission date and days to next admission
    df_temp['next_admission_date'] = df_temp.groupby('patient_key')['admission_date'].shift(-1)
    df_temp['days_to_next_admission'] = (
        df_temp['next_admission_date'] - df_temp['discharge_date']
    ).dt.days
    
    # Readmission flag strictly follows 30 days and CMS eligibility
    df_temp['readmission_flag'] = (
        (df_temp['is_eligible_index_encounter'] == 1) &
        (df_temp['days_to_next_admission'].notna()) &
        (df_temp['days_to_next_admission'] >= 0) &
        (df_temp['days_to_next_admission'] <= 30)
    ).astype(int)
    
    # Date keys (YYYYMMDD)
    df_temp['admission_date_key'] = df_temp['admission_date'].dt.strftime('%Y%m%d').astype(int)
    df_temp['discharge_date_key'] = df_temp['discharge_date'].dt.strftime('%Y%m%d').astype(int)
    
    # Save full temporal dataset
    df_temp.to_csv('data/processed/hospital_encounters_cleaned.csv', index=False)
    print(f"  Saved data/processed/hospital_encounters_cleaned.csv ({len(df_temp):,} rows)")
    
    print("\n[3/5] Building Star Schema Dimension Tables...")
    
    # --- DIM_PATIENT ---
    # Representative demographics per patient
    patient_demo = df_temp.groupby('patient_key').first().reset_index()
    
    # Age numeric midpoint
    age_midpoint_map = {
        '[0-10)': 5, '[10-20)': 15, '[20-30)': 25,
        '[30-40)': 35, '[40-50)': 45, '[50-60)': 55,
        '[60-70)': 65, '[70-80)': 75, '[80-90)': 85, '[90-100)': 95
    }
    patient_demo['age_num'] = patient_demo['age'].map(age_midpoint_map).fillna(65).astype(int)
    
    dim_patient = pd.DataFrame({
        'Patient_Key': patient_demo['patient_key'],
        'Patient_ID': patient_demo['patient_id_anon'],
        'Age': patient_demo['age_num'],
        'Age_Group': patient_demo['age_group'],
        'Gender': patient_demo['gender'],
        'Race': patient_demo['race']
    })
    dim_patient.to_csv('data/processed/dim_patient.csv', index=False)
    print(f"  Saved data/processed/dim_patient.csv ({len(dim_patient):,} unique patients)")
    
    # --- DIM_ADMISSION_TYPE ---
    admission_types = [
        {'Admission_Type_Key': 1, 'Admission_Type': 'Emergency'},
        {'Admission_Type_Key': 2, 'Admission_Type': 'Urgent'},
        {'Admission_Type_Key': 3, 'Admission_Type': 'Elective'},
        {'Admission_Type_Key': 4, 'Admission_Type': 'Newborn'},
        {'Admission_Type_Key': 5, 'Admission_Type': 'Not Available'},
        {'Admission_Type_Key': 6, 'Admission_Type': 'NULL/Unknown'},
        {'Admission_Type_Key': 7, 'Admission_Type': 'Trauma Center'},
        {'Admission_Type_Key': 8, 'Admission_Type': 'Not Mapped'}
    ]
    dim_admission_type = pd.DataFrame(admission_types)
    dim_admission_type.to_csv('data/processed/dim_admission_type.csv', index=False)
    print(f"  Saved data/processed/dim_admission_type.csv ({len(dim_admission_type)} records)")
    
    # --- DIM_DIAGNOSIS ---
    # Unique combinations of primary and secondary diagnosis categories
    diag_combos = df_temp[['primary_diagnosis_category', 'secondary_diagnosis_category']].drop_duplicates().reset_index(drop=True)
    diag_combos['Diagnosis_Key'] = diag_combos.index + 1
    diag_combos = diag_combos.rename(columns={
        'primary_diagnosis_category': 'Primary_Diagnosis',
        'secondary_diagnosis_category': 'Secondary_Diagnosis'
    })[['Diagnosis_Key', 'Primary_Diagnosis', 'Secondary_Diagnosis']]
    diag_combos.to_csv('data/processed/dim_diagnosis.csv', index=False)
    print(f"  Saved data/processed/dim_diagnosis.csv ({len(diag_combos)} records)")
    
    # Map Diagnosis_Key back to df_temp
    diag_key_map = {(row['Primary_Diagnosis'], row['Secondary_Diagnosis']): row['Diagnosis_Key'] 
                     for _, row in diag_combos.iterrows()}
    df_temp['diagnosis_key'] = df_temp.apply(
        lambda r: diag_key_map.get((r['primary_diagnosis_category'], r['secondary_diagnosis_category']), 1),
        axis=1
    )
    
    # --- DIM_DATE ---
    min_date = df_temp['admission_date'].min().date()
    max_date = df_temp['discharge_date'].max().date() + timedelta(days=60)
    
    date_range = pd.date_range(min_date, max_date)
    dim_date = pd.DataFrame({
        'Date_Key': date_range.strftime('%Y%m%d').astype(int),
        'Full_Date': date_range.strftime('%Y-%m-%d'),
        'Day': date_range.day,
        'Month': date_range.month,
        'Month_Name': date_range.strftime('%B'),
        'Quarter': date_range.quarter,
        'Year': date_range.year
    })
    dim_date.to_csv('data/processed/dim_date.csv', index=False)
    print(f"  Saved data/processed/dim_date.csv ({len(dim_date):,} dates from {min_date} to {max_date})")
    
    # --- FACT_ENCOUNTERS ---
    fact_encounters = pd.DataFrame({
        'Encounter_ID': df_temp['encounter_id'],
        'Patient_Key': df_temp['patient_key'],
        'Admission_Date_Key': df_temp['admission_date_key'],
        'Discharge_Date_Key': df_temp['discharge_date_key'],
        'Admission_Date': df_temp['admission_date'].dt.strftime('%Y-%m-%d'),
        'Discharge_Date': df_temp['discharge_date'].dt.strftime('%Y-%m-%d'),
        'Diagnosis_Key': df_temp['diagnosis_key'],
        'Admission_Type_Key': df_temp['admission_type_id'],
        'Length_Of_Stay': df_temp['length_of_stay'],
        'Readmission_Flag': df_temp['readmission_flag'],
        'Is_Eligible_Index': df_temp['is_eligible_index_encounter'],
        'Days_To_Next_Admission': df_temp['days_to_next_admission'],
        'Readmission_Category': df_temp['readmission_category'],
        'Num_Medications': df_temp['num_medications'],
        'Num_Lab_Procedures': df_temp['num_lab_procedures'],
        'Num_Procedures': df_temp['num_procedures']
    })
    fact_encounters.to_csv('data/processed/fact_encounters.csv', index=False)
    print(f"  Saved data/processed/fact_encounters.csv ({len(fact_encounters):,} encounters)")
    
    print("\n[5/5] Star schema dataset generation complete.")
    
    # Summary validation check
    eligible_count = (fact_encounters['Is_Eligible_Index'] == 1).sum()
    readmission_count = ((fact_encounters['Is_Eligible_Index'] == 1) & (fact_encounters['Readmission_Flag'] == 1)).sum()
    rate = round((readmission_count / eligible_count * 100), 2)
    print(f"Summary Check -> Eligible Encounters: {eligible_count:,} | Readmissions <= 30 Days: {readmission_count:,} | Rate: {rate}%")


if __name__ == '__main__':
    build_star_schema_and_datasets()
