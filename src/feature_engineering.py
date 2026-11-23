"""
Module: feature_engineering.py
Author: Senior Data Analyst & Data Engineer
Project: Patient Readmission Analysis - 30-Day Hospital Readmission

Description:
    Enriches patient encounter records with analytical features, clinical groupings,
    utilization metrics, and risk flags for descriptive and diagnostic healthcare analytics.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
from src.data_cleaning import map_icd9_to_category, map_age_group


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Applies standard feature engineering pipeline to patient encounter data.

    Features Created:
        - age_group: Standardized demographic cohorts (0-30, 31-50, 51-70, 71+).
        - length_of_stay: Inpatient duration in days.
        - los_category: Categorical binned length of stay (1-2 days, 3-5 days, 6-10 days, 11+ days).
        - primary_diagnosis_category: Clinical diagnostic category from primary diagnosis.
        - polypharmacy_flag: Indicator of high medication count (>= 15 medications).
        - high_utilizer_flag: Indicator for patients with multiple inpatient admissions.
        - utilization_tier: Frequency of hospital encounters (Single, Repeat [2-3], Frequent [4+]).

    Args:
        df: Input DataFrame.

    Returns:
        Feature-enriched DataFrame.
    """
    res = df.copy()
    
    # 1. Standardize Age Groups
    if 'age_group' not in res.columns:
        if 'age' in res.columns:
            res['age_group'] = res['age'].apply(map_age_group)
        else:
            res['age_group'] = 'Unknown'
            
    # 2. Length of Stay & Categorization
    if 'length_of_stay' not in res.columns:
        if 'time_in_hospital' in res.columns:
            res['length_of_stay'] = pd.to_numeric(res['time_in_hospital'], errors='coerce').fillna(1).astype(int)
        elif 'discharge_date' in res.columns and 'admission_date' in res.columns:
            res['admission_date'] = pd.to_datetime(res['admission_date'], errors='coerce')
            res['discharge_date'] = pd.to_datetime(res['discharge_date'], errors='coerce')
            res['length_of_stay'] = (res['discharge_date'] - res['admission_date']).dt.days.fillna(1).astype(int)
        else:
            res['length_of_stay'] = 1
            
    # Length of stay bins
    def bin_los(los: int) -> str:
        if los <= 2:
            return 'Short (1-2 Days)'
        elif los <= 5:
            return 'Moderate (3-5 Days)'
        elif los <= 10:
            return 'Extended (6-10 Days)'
        else:
            return 'Prolonged (11+ Days)'
            
    res['los_category'] = res['length_of_stay'].apply(bin_los)
    
    # 3. Clinical Diagnostic Grouping
    if 'primary_diagnosis_category' not in res.columns:
        diag_col = 'primary_diagnosis' if 'primary_diagnosis' in res.columns else ('diag_1' if 'diag_1' in res.columns else None)
        if diag_col:
            res['primary_diagnosis_category'] = res[diag_col].apply(map_icd9_to_category)
        else:
            res['primary_diagnosis_category'] = 'Other'
            
    # 4. Medication and Clinical Intensity
    if 'num_medications' in res.columns:
        med_numeric = pd.to_numeric(res['num_medications'], errors='coerce').fillna(0)
        res['polypharmacy_flag'] = (med_numeric >= 15).astype(int)
    else:
        res['polypharmacy_flag'] = 0
        
    # 5. Utilization Tiers
    patient_col = 'patient_id' if 'patient_id' in res.columns else ('patient_nbr' if 'patient_nbr' in res.columns else None)
    if patient_col:
        encounter_counts = res.groupby(patient_col)[patient_col].transform('count')
        res['patient_total_encounters'] = encounter_counts
        res['is_multiple_admission_patient'] = (encounter_counts > 1).astype(int)
        
        def assign_utilization_tier(cnt: int) -> str:
            if cnt == 1:
                return '1 Encounter (Single)'
            elif cnt <= 3:
                return '2-3 Encounters (Repeat)'
            else:
                return '4+ Encounters (Frequent Utilizer)'
                
        res['utilization_tier'] = encounter_counts.apply(assign_utilization_tier)
    else:
        res['patient_total_encounters'] = 1
        res['is_multiple_admission_patient'] = 0
        res['utilization_tier'] = '1 Encounter (Single)'
        
    return res
