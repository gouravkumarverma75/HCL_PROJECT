"""
Module: data_cleaning.py
Author: Senior Data Analyst & Data Engineer
Project: Patient Readmission Analysis - 30-Day Hospital Readmission

Description:
    Provides robust, modular data cleaning functions for hospital encounter data.
    Handles missing values, duplicate records, data type conversions, ICD-9 diagnosis
    standardization, and exclusion of ineligible clinical records (e.g., deceased patients).
"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any, Optional


def inspect_dataset(df: pd.DataFrame, dataset_name: str = "Dataset") -> Dict[str, Any]:
    """
    Performs comprehensive structural inspection of a dataset.

    Args:
        df: Pandas DataFrame to inspect.
        dataset_name: Human-readable identifier for reporting.

    Returns:
        Dictionary containing summary metrics and data health diagnostics.
    """
    total_rows = len(df)
    total_cols = len(df.columns)
    duplicate_rows = int(df.duplicated().sum())
    
    # Identify missing values ('?', NaN, None, empty string)
    missing_summary = {}
    for col in df.columns:
        null_count = int(df[col].isna().sum())
        qmark_count = int((df[col].astype(str).str.strip() == '?').sum())
        empty_count = int((df[col].astype(str).str.strip() == '').sum())
        total_missing = null_count + qmark_count + empty_count
        if total_missing > 0:
            missing_summary[col] = {
                'null_count': null_count,
                'qmark_count': qmark_count,
                'total_missing': total_missing,
                'percent': round((total_missing / total_rows) * 100, 2)
            }
            
    summary = {
        'dataset_name': dataset_name,
        'dimensions': (total_rows, total_cols),
        'total_rows': total_rows,
        'total_cols': total_cols,
        'duplicate_rows': duplicate_rows,
        'missing_summary': missing_summary,
        'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()}
    }
    return summary


def clean_synthetic_encounters(
    df_raw: pd.DataFrame,
    remove_invalid_dates: bool = True
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Cleans synthetic benchmark hospital encounter data.

    Args:
        df_raw: Raw synthetic encounters DataFrame.
        remove_invalid_dates: Whether to drop rows where discharge date is missing or precedes admission date.

    Returns:
        Tuple of (cleaned_df, cleaning_metrics_dict).
    """
    df = df_raw.copy()
    initial_rows = len(df)
    
    # 1. Deduplication on encounter_id
    duplicate_encounters = int(df.duplicated(subset=['encounter_id']).sum())
    df = df.drop_duplicates(subset=['encounter_id'], keep='first').copy()
    
    # 2. Handle missing patient IDs:
    # Retain them with explicit indicator or drop if required by downstream logic.
    missing_patient_id_count = int(df['patient_id'].isna().sum())
    
    # 3. Standardize and parse dates
    df['admission_date'] = pd.to_datetime(df['admission_date'], errors='coerce')
    df['discharge_date'] = pd.to_datetime(df['discharge_date'], errors='coerce')
    
    # 4. Handle invalid date logic
    invalid_dates_count = int((df['discharge_date'] < df['admission_date']).sum())
    missing_discharge_count = int(df['discharge_date'].isna().sum())
    
    if remove_invalid_dates:
        # Keep valid records: valid admission & discharge date, discharge >= admission, valid patient_id
        valid_mask = (
            df['patient_id'].notna() &
            df['admission_date'].notna() &
            df['discharge_date'].notna() &
            (df['discharge_date'] >= df['admission_date'])
        )
        df_cleaned = df[valid_mask].copy()
    else:
        df_cleaned = df.copy()
        
    # Calculate length of stay if not present
    df_cleaned['length_of_stay'] = (
        df_cleaned['discharge_date'] - df_cleaned['admission_date']
    ).dt.days
    
    metrics = {
        'initial_rows': initial_rows,
        'duplicates_removed': duplicate_encounters,
        'missing_patient_ids': missing_patient_id_count,
        'invalid_dates': invalid_dates_count,
        'missing_discharge_dates': missing_discharge_count,
        'final_rows': len(df_cleaned)
    }
    return df_cleaned, metrics


def map_icd9_to_category(val: Any) -> str:
    """
    Maps an ICD-9 diagnosis code to a high-level clinical category
    per healthcare research standards (Strack et al., 2014).
    """
    val_str = str(val).strip()
    if val_str in ['?', '', 'None', 'nan', 'NULL', 'null']:
        return 'Missing / Unknown'
    if val_str.startswith('V') or val_str.startswith('E'):
        return 'Other'
    
    try:
        code = float(val_str)
    except ValueError:
        return 'Other'
        
    if (390 <= code <= 459) or code == 785:
        return 'Circulatory'
    elif (460 <= code <= 519) or code == 786:
        return 'Respiratory'
    elif (520 <= code <= 579) or code == 787:
        return 'Digestive'
    elif int(code) == 250:
        return 'Diabetes'
    elif 800 <= code <= 999:
        return 'Injury'
    elif 710 <= code <= 739:
        return 'Musculoskeletal'
    elif (580 <= code <= 629) or code == 788:
        return 'Genitourinary'
    elif 140 <= code <= 239:
        return 'Neoplasms'
    else:
        return 'Other'


def map_age_group(age_val: Any) -> str:
    """
    Standardizes patient age into specified demographic tiers:
    0–30, 31–50, 51–70, and 71+.
    """
    if pd.isna(age_val):
        return 'Unknown'
        
    age_str = str(age_val).strip()
    # Handle bracket format e.g. '[40-50)'
    if age_str.startswith('['):
        bracket_map = {
            '[0-10)': '0-30',
            '[10-20)': '0-30',
            '[20-30)': '0-30',
            '[30-40)': '31-50',
            '[40-50)': '31-50',
            '[50-60)': '51-70',
            '[60-70)': '51-70',
            '[70-80)': '71+',
            '[80-90)': '71+',
            '[90-100)': '71+'
        }
        return bracket_map.get(age_str, 'Unknown')
        
    try:
        age_num = float(age_str)
        if age_num <= 30:
            return '0-30'
        elif age_num <= 50:
            return '31-50'
        elif age_num <= 70:
            return '51-70'
        else:
            return '71+'
    except ValueError:
        return 'Unknown'


def clean_uci_diabetic_data(
    file_path: str = 'data/raw/diabetic_data.csv'
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Cleans and standardizes the UCI 130-US Hospitals Diabetes dataset.

    Performs:
    1. Replacement of '?' with standard null representations.
    2. Removal of duplicate encounters.
    3. Removal of invalid gender values (e.g., 'Unknown/Invalid').
    4. Clinical mapping of ICD-9 diagnosis codes into clinical diagnostic categories.
    5. Standardized demographic age grouping.
    6. Identification of CMS non-eligible index discharges (expired patients & hospice).
    7. Standard admission type and discharge disposition labeling.

    Args:
        file_path: Path to diabetic_data.csv.

    Returns:
        Tuple of (cleaned_df, cleaning_metrics).
    """
    df = pd.read_csv(file_path, low_memory=False)
    initial_rows = len(df)
    
    # 1. Deduplicate by encounter_id
    duplicate_encounters = int(df.duplicated(subset=['encounter_id']).sum())
    df = df.drop_duplicates(subset=['encounter_id'], keep='first').copy()
    
    # 2. Gender cleaning: remove 'Unknown/Invalid' (typically ~3 rows in UCI dataset)
    invalid_gender_mask = df['gender'].isin(['Unknown/Invalid'])
    invalid_gender_count = int(invalid_gender_mask.sum())
    df = df[~invalid_gender_mask].copy()
    
    # 3. Race cleaning: standard fill for missing
    df['race'] = df['race'].replace('?', 'Other/Unknown')
    
    # 4. Map Age to Age Groups
    df['age_group'] = df['age'].apply(map_age_group)
    
    # 5. Length of stay
    df['length_of_stay'] = df['time_in_hospital'].astype(int)
    
    # 6. Diagnosis categorization
    df['primary_diagnosis_category'] = df['diag_1'].apply(map_icd9_to_category)
    df['secondary_diagnosis_category'] = df['diag_2'].apply(map_icd9_to_category)
    df['additional_diagnosis_category'] = df['diag_3'].apply(map_icd9_to_category)
    
    # 7. Admission Type Description Mapping
    admission_type_map = {
        1: 'Emergency',
        2: 'Urgent',
        3: 'Elective',
        4: 'Newborn',
        5: 'Not Available',
        6: 'NULL/Unknown',
        7: 'Trauma Center',
        8: 'Not Mapped'
    }
    df['admission_type'] = df['admission_type_id'].map(admission_type_map).fillna('Other')
    
    # 8. CMS Readmission Eligibility:
    # Expired IDs: 11 (Expired), 19 (Expired at home), 20 (Expired medical fac), 21 (Expired unknown)
    # Hospice IDs: 13 (Hospice home), 14 (Hospice medical fac)
    expired_ids = [11, 19, 20, 21]
    hospice_ids = [13, 14]
    
    df['is_expired'] = df['discharge_disposition_id'].isin(expired_ids).astype(int)
    df['is_hospice'] = df['discharge_disposition_id'].isin(hospice_ids).astype(int)
    df['is_eligible_index_encounter'] = (
        (~df['discharge_disposition_id'].isin(expired_ids + hospice_ids))
    ).astype(int)
    
    # 9. Hospital transfers (discharge_disposition_id 2: another short-term hospital)
    df['is_transfer'] = (df['discharge_disposition_id'] == 2).astype(int)
    
    # 10. Cleaned Readmission Targets
    # Original target: '<30', '>30', 'NO'
    df['readmitted_30_days'] = (
        (df['readmitted'] == '<30') & (df['is_eligible_index_encounter'] == 1)
    ).astype(int)
    
    df['readmission_category'] = df['readmitted'].map({
        '<30': 'Readmitted < 30 Days',
        '>30': 'Readmitted > 30 Days',
        'NO': 'No Readmission'
    }).fillna('No Readmission')
    
    metrics = {
        'initial_rows': initial_rows,
        'duplicates_removed': duplicate_encounters,
        'invalid_gender_removed': invalid_gender_count,
        'expired_encounters': int(df['is_expired'].sum()),
        'hospice_encounters': int(df['is_hospice'].sum()),
        'eligible_index_encounters': int(df['is_eligible_index_encounter'].sum()),
        'readmissions_30_days_count': int(df['readmitted_30_days'].sum()),
        'final_rows': len(df)
    }
    return df, metrics


if __name__ == '__main__':
    print("Testing data_cleaning.py module...")
    df_raw = pd.read_csv('data/raw/synthetic_hospital_encounters.csv')
    df_clean, metrics = clean_synthetic_encounters(df_raw)
    print("Synthetic cleaning metrics:", metrics)
