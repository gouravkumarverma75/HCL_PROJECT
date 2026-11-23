-- ============================================================================
-- SCRIPT: 03_load_data.sql
-- PROJECT: Patient Readmission Analysis - 30-Day Hospital Readmission
-- RDBMS: Oracle Database 12c / 19c / 21c / 23c Compatible
-- AUTHOR: Senior Oracle SQL Developer & Data Engineer
-- DESCRIPTION: Demonstrates production data loading techniques for Oracle:
--              Method 1: Direct SQL INSERT statements for dimensions and benchmark cohort.
--              Method 2: Oracle External Tables (ORACLE_LOADER) for large-scale CSV ingestion.
--              Method 3: SQL*Loader (.ctl) specifications for enterprise ETL.
-- ============================================================================

SET SERVEROUTPUT ON;
SET DEFINE OFF;

-- ============================================================================
-- METHOD 1: DIRECT INSERT STATEMENTS (Dimensions & Benchmark Verification Cohort)
-- ============================================================================

-- 1. Populate DIM_ADMISSION_TYPE
INSERT INTO DIM_ADMISSION_TYPE (Admission_Type_Key, Admission_Type) VALUES (1, 'Emergency');
INSERT INTO DIM_ADMISSION_TYPE (Admission_Type_Key, Admission_Type) VALUES (2, 'Urgent');
INSERT INTO DIM_ADMISSION_TYPE (Admission_Type_Key, Admission_Type) VALUES (3, 'Elective');
INSERT INTO DIM_ADMISSION_TYPE (Admission_Type_Key, Admission_Type) VALUES (4, 'Newborn');
INSERT INTO DIM_ADMISSION_TYPE (Admission_Type_Key, Admission_Type) VALUES (5, 'Not Available');
INSERT INTO DIM_ADMISSION_TYPE (Admission_Type_Key, Admission_Type) VALUES (6, 'NULL/Unknown');
INSERT INTO DIM_ADMISSION_TYPE (Admission_Type_Key, Admission_Type) VALUES (7, 'Trauma Center');
INSERT INTO DIM_ADMISSION_TYPE (Admission_Type_Key, Admission_Type) VALUES (8, 'Not Mapped');
COMMIT;

-- 2. Populate Core Diagnostic Categories in DIM_DIAGNOSIS
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (1, 'Circulatory', 'Diabetes');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (2, 'Circulatory', 'Circulatory');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (3, 'Diabetes', 'Circulatory');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (4, 'Diabetes', 'Diabetes');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (5, 'Respiratory', 'Circulatory');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (6, 'Respiratory', 'Diabetes');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (7, 'Digestive', 'Diabetes');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (8, 'Injury', 'Other');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (9, 'Genitourinary', 'Diabetes');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (10, 'Musculoskeletal', 'Other');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (11, 'Neoplasms', 'Other');
INSERT INTO DIM_DIAGNOSIS (Diagnosis_Key, Primary_Diagnosis, Secondary_Diagnosis) VALUES (12, 'Other', 'Other');
COMMIT;

-- 3. Populate DIM_DATE (Sample Range: 2023-01-01 to 2023-12-31)
INSERT INTO DIM_DATE (Date_Key, Full_Date, Day, Month, Month_Name, Quarter, Year)
SELECT 
    TO_NUMBER(TO_CHAR(d, 'YYYYMMDD')) AS Date_Key,
    d AS Full_Date,
    TO_NUMBER(TO_CHAR(d, 'DD')) AS Day,
    TO_NUMBER(TO_CHAR(d, 'MM')) AS Month,
    TO_CHAR(d, 'Month') AS Month_Name,
    TO_NUMBER(TO_CHAR(d, 'Q')) AS Quarter,
    TO_NUMBER(TO_CHAR(d, 'YYYY')) AS Year
FROM (
    SELECT DATE '2023-01-01' + LEVEL - 1 AS d
    FROM DUAL
    CONNECT BY LEVEL <= 365
);
COMMIT;

-- 4. Populate Sample Benchmark Patients in DIM_PATIENT
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (1, 'PT_000001', 65, '51-70', 'Female', 'Caucasian');
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (2, 'PT_000002', 74, '71+', 'Male', 'Caucasian');
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (3, 'PT_000003', 48, '31-50', 'Female', 'AfricanAmerican');
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (4, 'PT_000004', 28, '0-30', 'Male', 'Hispanic');
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (5, 'PT_000005', 78, '71+', 'Female', 'Caucasian');
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (8, 'PT_000008', 69, '51-70', 'Male', 'AfricanAmerican');
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (11, 'PT_000011', 64, '51-70', 'Male', 'Caucasian');
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (12, 'PT_000012', 72, '71+', 'Female', 'Caucasian');
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (13, 'PT_000013', 58, '51-70', 'Male', 'Hispanic');
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (14, 'PT_000014', 82, '71+', 'Female', 'Caucasian');
INSERT INTO DIM_PATIENT (Patient_Key, Patient_ID, Age, Age_Group, Gender, Race) VALUES (15, 'PT_000015', 67, '51-70', 'Female', 'Caucasian');
COMMIT;

-- 5. Populate Sample Benchmark Encounters in FACT_ENCOUNTERS
-- P001: 10-day readmission
INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (1001, 1, 20230105, 20230110, DATE '2023-01-05', DATE '2023-01-10', 1, 1, 5, 1, 1, 10, 'Readmitted <= 30 Days', 15);

INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (1002, 1, 20230120, 20230124, DATE '2023-01-20', DATE '2023-01-24', 2, 1, 4, 0, 1, NULL, 'No Readmission', 18);

-- P002: Exactly 30-day readmission
INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (2001, 2, 20230201, 20230205, DATE '2023-02-01', DATE '2023-02-05', 3, 2, 4, 1, 1, 30, 'Readmitted <= 30 Days', 12);

INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (2002, 2, 20230307, 20230311, DATE '2023-03-07', DATE '2023-03-11', 4, 1, 4, 0, 1, NULL, 'No Readmission', 14);

-- P003: 31-day readmission (>30 days)
INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (3001, 3, 20230110, 20230115, DATE '2023-01-10', DATE '2023-01-15', 7, 3, 5, 0, 1, 31, 'Readmitted > 30 Days', 10);

INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (3002, 3, 20230215, 20230218, DATE '2023-02-15', DATE '2023-02-18', 7, 3, 3, 0, 1, NULL, 'No Readmission', 9);

-- P004: Single admission
INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (4001, 4, 20230310, 20230314, DATE '2023-03-10', DATE '2023-03-14', 5, 1, 4, 0, 1, NULL, 'No Readmission', 7);

-- P005: Multi-admission chain within 30 days
INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (5001, 5, 20230401, 20230405, DATE '2023-04-01', DATE '2023-04-05', 1, 1, 4, 1, 1, 10, 'Readmitted <= 30 Days', 22);

INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (5002, 5, 20230415, 20230420, DATE '2023-04-15', DATE '2023-04-20', 2, 1, 5, 1, 1, 8, 'Readmitted <= 30 Days', 24);

INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (5003, 5, 20230428, 20230502, DATE '2023-04-28', DATE '2023-05-02', 1, 1, 4, 0, 1, NULL, 'No Readmission', 25);

-- P014: Expired in hospital (CMS Ineligible)
INSERT INTO FACT_ENCOUNTERS (Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key, Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key, Length_Of_Stay, Readmission_Flag, Is_Eligible_Index, Days_To_Next_Admission, Readmission_Category, Num_Medications)
VALUES (14001, 14, 20230410, 20230418, DATE '2023-04-10', DATE '2023-04-18', 2, 1, 8, 0, 0, NULL, 'Ineligible / Expired', 26);

COMMIT;

PROMPT Direct SQL inserts completed successfully.


-- ============================================================================
-- METHOD 2: ORACLE EXTERNAL TABLE INGESTION (For Production CSV Loading)
-- ============================================================================
/*
-- 1. Create Oracle DIRECTORY pointing to data/processed/
CREATE OR REPLACE DIRECTORY READMISSION_DATA_DIR AS '/path/to/patient-readmission-analysis/data/processed';
GRANT READ, WRITE ON DIRECTORY READMISSION_DATA_DIR TO PUBLIC;

-- 2. Define External Table over fact_encounters.csv
CREATE TABLE EXT_FACT_ENCOUNTERS (
    Encounter_ID            NUMBER(12),
    Patient_Key             NUMBER(10),
    Admission_Date_Key      NUMBER(8),
    Discharge_Date_Key      NUMBER(8),
    Admission_Date_Char     VARCHAR2(20),
    Discharge_Date_Char     VARCHAR2(20),
    Diagnosis_Key           NUMBER(10),
    Admission_Type_Key      NUMBER(5),
    Length_Of_Stay          NUMBER(4),
    Readmission_Flag        NUMBER(1),
    Is_Eligible_Index       NUMBER(1),
    Days_To_Next_Admission  NUMBER(5),
    Readmission_Category    VARCHAR2(50),
    Num_Medications         NUMBER(4),
    Num_Lab_Procedures      NUMBER(4),
    Num_Procedures          NUMBER(4)
)
ORGANIZATION EXTERNAL (
    TYPE ORACLE_LOADER
    DEFAULT DIRECTORY READMISSION_DATA_DIR
    ACCESS PARAMETERS (
        RECORDS DELIMITED BY NEWLINE
        SKIP 1
        FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
        MISSING FIELD VALUES ARE NULL
    )
    LOCATION ('fact_encounters.csv')
)
REJECT LIMIT UNLIMITED;

-- 3. Ingest from External Table into FACT_ENCOUNTERS
INSERT /*+ APPEND */ INTO FACT_ENCOUNTERS (
    Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key,
    Admission_Date, Discharge_Date, Diagnosis_Key, Admission_Type_Key,
    Length_Of_Stay, Readmission_Flag, Is_Eligible_Index,
    Days_To_Next_Admission, Readmission_Category,
    Num_Medications, Num_Lab_Procedures, Num_Procedures
)
SELECT 
    Encounter_ID, Patient_Key, Admission_Date_Key, Discharge_Date_Key,
    TO_DATE(Admission_Date_Char, 'YYYY-MM-DD'),
    TO_DATE(Discharge_Date_Char, 'YYYY-MM-DD'),
    Diagnosis_Key, Admission_Type_Key,
    Length_Of_Stay, Readmission_Flag, Is_Eligible_Index,
    Days_To_Next_Admission, Readmission_Category,
    Num_Medications, Num_Lab_Procedures, Num_Procedures
FROM EXT_FACT_ENCOUNTERS;
COMMIT;
*/

-- ============================================================================
-- METHOD 3: SQL*LOADER (.ctl) SPECIFICATION TEMPLATE
-- ============================================================================
/*
-- Save as load_fact_encounters.ctl:
-- Run: sqlldr userid=hr/hr@XE control=load_fact_encounters.ctl log=load.log
OPTIONS (SKIP=1, DIRECT=TRUE, BINDSIZE=1048576, ROWS=50000)
LOAD DATA
INFILE 'fact_encounters.csv'
INTO TABLE FACT_ENCOUNTERS
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    Encounter_ID,
    Patient_Key,
    Admission_Date_Key,
    Discharge_Date_Key,
    Admission_Date DATE "YYYY-MM-DD",
    Discharge_Date DATE "YYYY-MM-DD",
    Diagnosis_Key,
    Admission_Type_Key,
    Length_Of_Stay,
    Readmission_Flag,
    Is_Eligible_Index,
    Days_To_Next_Admission,
    Readmission_Category,
    Num_Medications,
    Num_Lab_Procedures,
    Num_Procedures
)
*/
