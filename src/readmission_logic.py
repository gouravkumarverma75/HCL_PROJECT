"""
Module: readmission_logic.py
Author: Senior Data Analyst & Data Engineer
Project: Patient Readmission Analysis - 30-Day Hospital Readmission

Description:
    Implements the core 30-day hospital readmission flag logic with strict handling
    of clinical eligibility (CMS guidelines), hospital transfers, same-day returns,
    multi-admission sequences, out-of-order encounters, and missing patient identifiers.
"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any, Optional, List


def calculate_30day_readmissions(
    df: pd.DataFrame,
    patient_id_col: str = 'patient_id',
    encounter_id_col: str = 'encounter_id',
    admission_date_col: str = 'admission_date',
    discharge_date_col: str = 'discharge_date',
    disposition_id_col: Optional[str] = 'discharge_disposition_id',
    disposition_col: Optional[str] = 'discharge_disposition'
) -> pd.DataFrame:
    """
    Computes whether each hospital encounter was followed by an unplanned readmission
    within a 30-day window following discharge.

    Methodology:
        1. Evaluates records with valid, non-null patient identifiers independently.
        2. Sorts chronological encounters per patient by admission date and encounter ID.
        3. Validates CMS index discharge eligibility (excludes in-hospital mortality & hospice).
        4. Identifies hospital-to-hospital transfers to avoid false-positive readmission flags.
        5. Computes day delta: (next_admission_date - current_discharge_date).
        6. Flags readmission_30_days = 1 if 0 <= delta <= 30 days.

    Args:
        df: Input DataFrame containing patient encounter records.
        patient_id_col: Name of the patient identifier column.
        encounter_id_col: Name of the encounter identifier column.
        admission_date_col: Name of the admission date column.
        discharge_date_col: Name of the discharge date column.
        disposition_id_col: Optional column with discharge disposition numeric ID.
        disposition_col: Optional column with discharge disposition text.

    Returns:
        Augmented DataFrame with readmission flags, day deltas, and categorization.
    """
    res = df.copy()
    
    # 1. Parse dates safely
    res[admission_date_col] = pd.to_datetime(res[admission_date_col], errors='coerce')
    res[discharge_date_col] = pd.to_datetime(res[discharge_date_col], errors='coerce')
    
    # 2. Initialize output fields
    res['next_admission_date'] = pd.NaT
    res['days_to_next_admission'] = np.nan
    res['readmission_30_days'] = 0
    res['readmission_category'] = 'No Readmission'
    res['is_eligible_index_encounter'] = 1
    res['days_since_previous_discharge'] = np.nan
    res['previous_admission_count'] = 0
    
    # 3. Handle missing patient IDs explicitly:
    # Missing patient IDs must NEVER be grouped together. Each is treated as an isolated encounter.
    missing_patient_mask = res[patient_id_col].isna() | (res[patient_id_col].astype(str).str.strip().isin(['', 'nan', 'None']))
    res.loc[missing_patient_mask, 'readmission_category'] = 'Missing Patient ID'
    res.loc[missing_patient_mask, 'is_eligible_index_encounter'] = 0
    
    # 4. Handle missing or invalid dates
    invalid_dates_mask = (
        res[admission_date_col].isna() | 
        res[discharge_date_col].isna() | 
        (res[discharge_date_col] < res[admission_date_col])
    )
    res.loc[invalid_dates_mask, 'readmission_category'] = 'Invalid Dates'
    res.loc[invalid_dates_mask, 'is_eligible_index_encounter'] = 0
    
    # 5. CMS Ineligibility Criteria (Expired & Hospice)
    # IDs: 11, 19, 20, 21 = Expired; 13, 14 = Hospice
    expired_ids = [11, 19, 20, 21]
    hospice_ids = [13, 14]
    transfer_ids = [2]  # Discharged/transferred to another short term hospital
    
    if disposition_id_col and disposition_id_col in res.columns:
        is_expired = res[disposition_id_col].isin(expired_ids)
        is_hospice = res[disposition_id_col].isin(hospice_ids)
        is_transfer = res[disposition_id_col].isin(transfer_ids)
    elif disposition_col and disposition_col in res.columns:
        disp_lower = res[disposition_col].astype(str).str.lower()
        is_expired = disp_lower.str.contains('expired|died')
        is_hospice = disp_lower.str.contains('hospice')
        is_transfer = disp_lower.str.contains('transferred to another short-term')
    else:
        is_expired = pd.Series(False, index=res.index)
        is_hospice = pd.Series(False, index=res.index)
        is_transfer = pd.Series(False, index=res.index)
        
    res.loc[is_expired, 'is_eligible_index_encounter'] = 0
    res.loc[is_expired, 'readmission_category'] = 'Ineligible / Expired'
    
    res.loc[is_hospice, 'is_eligible_index_encounter'] = 0
    res.loc[is_hospice, 'readmission_category'] = 'Ineligible / Hospice'
    
    # 6. Process valid patient records
    valid_mask = ~missing_patient_mask & ~invalid_dates_mask
    valid_indices = res[valid_mask].index
    
    # Sort by patient_id, admission_date, encounter_id
    sorted_df = res.loc[valid_indices].sort_values(
        by=[patient_id_col, admission_date_col, encounter_id_col]
    ).copy()
    
    # Compute chronological sequences per patient
    # Previous discharge date
    sorted_df['prev_discharge_date'] = sorted_df.groupby(patient_id_col)[discharge_date_col].shift(1)
    sorted_df['days_since_previous_discharge'] = (
        sorted_df[admission_date_col] - sorted_df['prev_discharge_date']
    ).dt.days
    
    # Cumulative count of previous admissions
    sorted_df['previous_admission_count'] = sorted_df.groupby(patient_id_col).cumcount()
    
    # Next admission date
    sorted_df['next_admission_date'] = sorted_df.groupby(patient_id_col)[admission_date_col].shift(-1)
    
    # Next discharge disposition & transfer checking
    if disposition_id_col and disposition_id_col in sorted_df.columns:
        curr_is_transfer = sorted_df[disposition_id_col].isin(transfer_ids)
    elif disposition_col and disposition_col in sorted_df.columns:
        curr_is_transfer = sorted_df[disposition_col].astype(str).str.lower().str.contains('transferred to another short-term')
    else:
        curr_is_transfer = pd.Series(False, index=sorted_df.index)
        
    # Days difference to next admission
    sorted_df['days_to_next_admission'] = (
        sorted_df['next_admission_date'] - sorted_df[discharge_date_col]
    ).dt.days
    
    # Iterate through records or vectorized assignment
    for idx, row in sorted_df.iterrows():
        # If in-hospital mortality or hospice, keep ineligible
        if row['is_eligible_index_encounter'] == 0:
            continue
            
        days = row['days_to_next_admission']
        if pd.isna(days):
            sorted_df.at[idx, 'readmission_30_days'] = 0
            sorted_df.at[idx, 'readmission_category'] = 'No Readmission'
        else:
            # Check if this encounter was a hospital transfer
            if curr_is_transfer.loc[idx] and days <= 1:
                sorted_df.at[idx, 'readmission_30_days'] = 0
                sorted_df.at[idx, 'readmission_category'] = 'Hospital Transfer'
                sorted_df.at[idx, 'is_eligible_index_encounter'] = 0
            elif 0 <= days <= 30:
                sorted_df.at[idx, 'readmission_30_days'] = 1
                sorted_df.at[idx, 'readmission_category'] = 'Readmitted <= 30 Days'
            elif days > 30:
                sorted_df.at[idx, 'readmission_30_days'] = 0
                sorted_df.at[idx, 'readmission_category'] = 'Readmitted > 30 Days'
            else:
                # Negative days indicates overlapping dates / data quality issue
                sorted_df.at[idx, 'readmission_30_days'] = 0
                sorted_df.at[idx, 'readmission_category'] = 'Overlapping / Invalid Dates'
                sorted_df.at[idx, 'is_eligible_index_encounter'] = 0

    # Merge results back into original DataFrame
    update_cols = [
        'next_admission_date',
        'days_to_next_admission',
        'readmission_30_days',
        'readmission_category',
        'is_eligible_index_encounter',
        'days_since_previous_discharge',
        'previous_admission_count'
    ]
    res.loc[sorted_df.index, update_cols] = sorted_df[update_cols]
    
    return res


def compute_readmission_rate(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculates the 30-Day Hospital Readmission Rate using standard CMS methodology:
    
    30-Day Readmission Rate = 
        (Eligible Index Encounters Readmitted <= 30 Days / Total Eligible Index Encounters) * 100

    Args:
        df: DataFrame processed by calculate_30day_readmissions.

    Returns:
        Dictionary with numerator, denominator, readmission rate, and exclusions breakdown.
    """
    eligible_mask = df['is_eligible_index_encounter'] == 1
    total_encounters = len(df)
    eligible_encounters = int(eligible_mask.sum())
    readmissions_30 = int((eligible_mask & (df['readmission_30_days'] == 1)).sum())
    
    rate = round((readmissions_30 / eligible_encounters * 100), 2) if eligible_encounters > 0 else 0.0
    
    ineligible_breakdown = df[~eligible_mask]['readmission_category'].value_counts().to_dict()
    
    return {
        'total_encounters': total_encounters,
        'eligible_index_encounters': eligible_encounters,
        'readmissions_30_days': readmissions_30,
        'readmission_rate_pct': rate,
        'excluded_ineligible_encounters': total_encounters - eligible_encounters,
        'ineligible_breakdown': ineligible_breakdown
    }
