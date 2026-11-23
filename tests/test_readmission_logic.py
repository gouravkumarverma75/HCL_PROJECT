"""
Unit Tests: test_readmission_logic.py
Project: Patient Readmission Analysis - 30-Day Hospital Readmission

Tests the core 30-day readmission flag algorithm across 10 critical clinical and administrative edge cases:
1. Patient readmitted after 10 days.
2. Patient readmitted after exactly 30 days (boundary).
3. Patient readmitted after 31 days (boundary).
4. Patient with only one admission.
5. Patient with multiple admissions within 30 days.
6. Patient with missing Patient ID.
7. Patient with duplicate encounter records.
8. Patient transferred between hospitals.
9. Patient with admissions in incorrect date order.
10. Patient with missing discharge date.
"""

import pytest
import pandas as pd
import numpy as np
import sys
import os

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.readmission_logic import calculate_30day_readmissions
from src.data_cleaning import clean_synthetic_encounters


@pytest.fixture
def synthetic_data():
    """Loads raw synthetic benchmark dataset."""
    return pd.read_csv('data/raw/synthetic_hospital_encounters.csv')


def test_scenario_01_readmission_after_10_days():
    """Scenario 1: Patient readmitted after 10 days (Discharged 2023-01-10, Re-admitted 2023-01-20)."""
    df = pd.DataFrame([
        {'encounter_id': 1001, 'patient_id': 'P001', 'admission_date': '2023-01-05', 'discharge_date': '2023-01-10', 'discharge_disposition_id': 1},
        {'encounter_id': 1002, 'patient_id': 'P001', 'admission_date': '2023-01-20', 'discharge_date': '2023-01-24', 'discharge_disposition_id': 1}
    ])
    res = calculate_30day_readmissions(df)
    enc1 = res[res['encounter_id'] == 1001].iloc[0]
    enc2 = res[res['encounter_id'] == 1002].iloc[0]
    
    assert enc1['days_to_next_admission'] == 10
    assert enc1['readmission_30_days'] == 1
    assert enc1['readmission_category'] == 'Readmitted <= 30 Days'
    assert enc2['readmission_30_days'] == 0


def test_scenario_02_readmission_exactly_30_days():
    """Scenario 2: Patient readmitted after exactly 30 days (Boundary check: Feb 5 to Mar 7 = 30 days)."""
    df = pd.DataFrame([
        {'encounter_id': 2001, 'patient_id': 'P002', 'admission_date': '2023-02-01', 'discharge_date': '2023-02-05', 'discharge_disposition_id': 1},
        {'encounter_id': 2002, 'patient_id': 'P002', 'admission_date': '2023-03-07', 'discharge_date': '2023-03-11', 'discharge_disposition_id': 1}
    ])
    res = calculate_30day_readmissions(df)
    enc1 = res[res['encounter_id'] == 2001].iloc[0]
    
    # 2023 is not a leap year: Feb has 28 days -> Feb 5 to Feb 28 = 23 days + 7 days in March = 30 days
    assert enc1['days_to_next_admission'] == 30
    assert enc1['readmission_30_days'] == 1
    assert enc1['readmission_category'] == 'Readmitted <= 30 Days'


def test_scenario_03_readmission_after_31_days():
    """Scenario 3: Patient readmitted after 31 days (Boundary check beyond 30 days)."""
    df = pd.DataFrame([
        {'encounter_id': 3001, 'patient_id': 'P003', 'admission_date': '2023-01-10', 'discharge_date': '2023-01-15', 'discharge_disposition_id': 1},
        {'encounter_id': 3002, 'patient_id': 'P003', 'admission_date': '2023-02-15', 'discharge_date': '2023-02-18', 'discharge_disposition_id': 1}
    ])
    res = calculate_30day_readmissions(df)
    enc1 = res[res['encounter_id'] == 3001].iloc[0]
    
    # Jan 15 to Feb 15 = 31 days
    assert enc1['days_to_next_admission'] == 31
    assert enc1['readmission_30_days'] == 0
    assert enc1['readmission_category'] == 'Readmitted > 30 Days'


def test_scenario_04_single_admission_only():
    """Scenario 4: Patient with only one admission."""
    df = pd.DataFrame([
        {'encounter_id': 4001, 'patient_id': 'P004', 'admission_date': '2023-03-10', 'discharge_date': '2023-03-14', 'discharge_disposition_id': 1}
    ])
    res = calculate_30day_readmissions(df)
    enc1 = res.iloc[0]
    
    assert pd.isna(enc1['days_to_next_admission'])
    assert enc1['readmission_30_days'] == 0
    assert enc1['readmission_category'] == 'No Readmission'


def test_scenario_05_multiple_admissions_within_30_days():
    """Scenario 5: Patient with multiple admissions within 30 days (Chain of encounters)."""
    df = pd.DataFrame([
        {'encounter_id': 5001, 'patient_id': 'P005', 'admission_date': '2023-04-01', 'discharge_date': '2023-04-05', 'discharge_disposition_id': 1},
        {'encounter_id': 5002, 'patient_id': 'P005', 'admission_date': '2023-04-15', 'discharge_date': '2023-04-20', 'discharge_disposition_id': 1},
        {'encounter_id': 5003, 'patient_id': 'P005', 'admission_date': '2023-04-28', 'discharge_date': '2023-05-02', 'discharge_disposition_id': 1}
    ])
    res = calculate_30day_readmissions(df)
    
    enc1 = res[res['encounter_id'] == 5001].iloc[0]
    enc2 = res[res['encounter_id'] == 5002].iloc[0]
    enc3 = res[res['encounter_id'] == 5003].iloc[0]
    
    # 5001 -> 5002: Apr 5 to Apr 15 = 10 days (Readmitted <= 30)
    assert enc1['days_to_next_admission'] == 10
    assert enc1['readmission_30_days'] == 1
    
    # 5002 -> 5003: Apr 20 to Apr 28 = 8 days (Readmitted <= 30)
    assert enc2['days_to_next_admission'] == 8
    assert enc2['readmission_30_days'] == 1
    
    # 5003 has no subsequent encounter
    assert pd.isna(enc3['days_to_next_admission'])
    assert enc3['readmission_30_days'] == 0


def test_scenario_06_missing_patient_id():
    """Scenario 6: Patient with missing Patient ID."""
    df = pd.DataFrame([
        {'encounter_id': 6001, 'patient_id': None, 'admission_date': '2023-05-01', 'discharge_date': '2023-05-04', 'discharge_disposition_id': 1},
        {'encounter_id': 6002, 'patient_id': np.nan, 'admission_date': '2023-05-10', 'discharge_date': '2023-05-14', 'discharge_disposition_id': 1}
    ])
    res = calculate_30day_readmissions(df)
    
    # Records with missing patient IDs must not be grouped together
    for _, row in res.iterrows():
        assert row['readmission_30_days'] == 0
        assert row['readmission_category'] == 'Missing Patient ID'
        assert row['is_eligible_index_encounter'] == 0


def test_scenario_07_duplicate_encounter_records():
    """Scenario 7: Duplicate encounter records deduplication."""
    df = pd.DataFrame([
        {'encounter_id': 7001, 'patient_id': 'P007', 'admission_date': '2023-05-10', 'discharge_date': '2023-05-13', 'discharge_disposition_id': 1},
        {'encounter_id': 7001, 'patient_id': 'P007', 'admission_date': '2023-05-10', 'discharge_date': '2023-05-13', 'discharge_disposition_id': 1}
    ])
    cleaned_df, metrics = clean_synthetic_encounters(df)
    assert metrics['duplicates_removed'] == 1
    assert len(cleaned_df) == 1


def test_scenario_08_patient_transferred():
    """Scenario 8: Patient transferred between hospitals (discharge_disposition_id 2)."""
    df = pd.DataFrame([
        {'encounter_id': 8001, 'patient_id': 'P008', 'admission_date': '2023-06-01', 'discharge_date': '2023-06-03', 'discharge_disposition_id': 2},
        {'encounter_id': 8002, 'patient_id': 'P008', 'admission_date': '2023-06-03', 'discharge_date': '2023-06-08', 'discharge_disposition_id': 1}
    ])
    res = calculate_30day_readmissions(df)
    enc1 = res[res['encounter_id'] == 8001].iloc[0]
    
    # Encounter 8001 was a transfer (same day next admission)
    assert enc1['readmission_30_days'] == 0
    assert enc1['readmission_category'] == 'Hospital Transfer'
    assert enc1['is_eligible_index_encounter'] == 0


def test_scenario_09_out_of_order_encounters():
    """Scenario 9: Encounters in incorrect date order."""
    df = pd.DataFrame([
        # Later encounter listed first
        {'encounter_id': 9002, 'patient_id': 'P009', 'admission_date': '2023-07-20', 'discharge_date': '2023-07-25', 'discharge_disposition_id': 1},
        # Earlier encounter listed second
        {'encounter_id': 9001, 'patient_id': 'P009', 'admission_date': '2023-06-25', 'discharge_date': '2023-06-30', 'discharge_disposition_id': 1}
    ])
    res = calculate_30day_readmissions(df)
    
    enc1 = res[res['encounter_id'] == 9001].iloc[0]
    enc2 = res[res['encounter_id'] == 9002].iloc[0]
    
    # 9001: June 30 discharge to July 20 admission = 20 days (Readmitted <= 30)
    assert enc1['days_to_next_admission'] == 20
    assert enc1['readmission_30_days'] == 1
    assert enc2['readmission_30_days'] == 0


def test_scenario_10_missing_discharge_date():
    """Scenario 10: Missing discharge date."""
    df = pd.DataFrame([
        {'encounter_id': 10001, 'patient_id': 'P010', 'admission_date': '2023-08-01', 'discharge_date': None, 'discharge_disposition_id': 1}
    ])
    res = calculate_30day_readmissions(df)
    enc = res.iloc[0]
    
    assert enc['readmission_category'] == 'Invalid Dates'
    assert enc['readmission_30_days'] == 0
    assert enc['is_eligible_index_encounter'] == 0


def test_full_synthetic_cohort_pipeline(synthetic_data):
    """Verifies that the entire synthetic cohort processes without exceptions."""
    res = calculate_30day_readmissions(synthetic_data)
    assert len(res) == len(synthetic_data)
    assert 'readmission_30_days' in res.columns
    assert 'days_to_next_admission' in res.columns
    assert res['readmission_30_days'].isin([0, 1]).all()
