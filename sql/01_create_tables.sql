-- ============================================================================
-- SCRIPT: 01_create_tables.sql
-- PROJECT: Patient Readmission Analysis - 30-Day Hospital Readmission
-- RDBMS: Oracle Database 12c / 19c / 21c / 23c Compatible
-- AUTHOR: Senior Oracle SQL Developer & Data Engineer
-- DESCRIPTION: Creates the core FACT_ENCOUNTERS table with constraints,
--              foreign keys, check constraints, and performance indexes.
-- ============================================================================

-- Clean up existing fact table if present
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE FACT_ENCOUNTERS CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

-- ----------------------------------------------------------------------------
-- FACT_ENCOUNTERS
-- Granularity: One row per inpatient hospital encounter.
-- ----------------------------------------------------------------------------
CREATE TABLE FACT_ENCOUNTERS (
    Encounter_ID            NUMBER(12)      NOT NULL,
    Patient_Key             NUMBER(10)      NOT NULL,
    Admission_Date_Key      NUMBER(8)       NOT NULL,
    Discharge_Date_Key      NUMBER(8)       NOT NULL,
    Admission_Date          DATE            NOT NULL,
    Discharge_Date          DATE            NOT NULL,
    Diagnosis_Key           NUMBER(10)      NOT NULL,
    Admission_Type_Key      NUMBER(5)       NOT NULL,
    Length_Of_Stay          NUMBER(4)       DEFAULT 1 NOT NULL,
    Readmission_Flag        NUMBER(1)       DEFAULT 0 NOT NULL,
    Is_Eligible_Index       NUMBER(1)       DEFAULT 1 NOT NULL,
    Days_To_Next_Admission  NUMBER(5),
    Readmission_Category    VARCHAR2(50)    DEFAULT 'No Readmission',
    Num_Medications         NUMBER(4)       DEFAULT 0,
    Num_Lab_Procedures      NUMBER(4)       DEFAULT 0,
    Num_Procedures          NUMBER(4)       DEFAULT 0,
    Created_Timestamp       TIMESTAMP       DEFAULT SYSTIMESTAMP,
    
    -- Constraints
    CONSTRAINT PK_FACT_ENCOUNTERS PRIMARY KEY (Encounter_ID),
    CONSTRAINT CK_LOS_POSITIVE CHECK (Length_Of_Stay >= 0),
    CONSTRAINT CK_DATES_CHRONO CHECK (Discharge_Date >= Admission_Date),
    CONSTRAINT CK_READMISSION_FLAG CHECK (Readmission_Flag IN (0, 1)),
    CONSTRAINT CK_ELIGIBLE_INDEX CHECK (Is_Eligible_Index IN (0, 1)),
    
    -- Foreign Key Constraints
    CONSTRAINT FK_FACT_PATIENT FOREIGN KEY (Patient_Key)
        REFERENCES DIM_PATIENT (Patient_Key),
    CONSTRAINT FK_FACT_ADM_DATE FOREIGN KEY (Admission_Date_Key)
        REFERENCES DIM_DATE (Date_Key),
    CONSTRAINT FK_FACT_DISCH_DATE FOREIGN KEY (Discharge_Date_Key)
        REFERENCES DIM_DATE (Date_Key),
    CONSTRAINT FK_FACT_DIAGNOSIS FOREIGN KEY (Diagnosis_Key)
        REFERENCES DIM_DIAGNOSIS (Diagnosis_Key),
    CONSTRAINT FK_FACT_ADM_TYPE FOREIGN KEY (Admission_Type_Key)
        REFERENCES DIM_ADMISSION_TYPE (Admission_Type_Key)
);

COMMENT ON TABLE FACT_ENCOUNTERS IS 'Fact table capturing hospital inpatient admissions and readmission outcomes.';
COMMENT ON COLUMN FACT_ENCOUNTERS.Encounter_ID IS 'Unique hospital visit/encounter identifier.';
COMMENT ON COLUMN FACT_ENCOUNTERS.Readmission_Flag IS '1 if patient was readmitted within 30 days of discharge; 0 otherwise.';
COMMENT ON COLUMN FACT_ENCOUNTERS.Is_Eligible_Index IS '1 if encounter is an eligible index admission per CMS rules (excludes mortality/hospice).';

-- ----------------------------------------------------------------------------
-- Performance Indexes for Analytics, Self-Joins, and Star Schema Filtering
-- ----------------------------------------------------------------------------
-- Index for Self-Join operations (Patient + Date range)
CREATE INDEX IDX_FACT_PT_DATES ON FACT_ENCOUNTERS(Patient_Key, Admission_Date, Discharge_Date);

-- Foreign Key indexing for join performance
CREATE INDEX IDX_FACT_PATIENT_KEY ON FACT_ENCOUNTERS(Patient_Key);
CREATE INDEX IDX_FACT_ADM_DATE_KEY ON FACT_ENCOUNTERS(Admission_Date_Key);
CREATE INDEX IDX_FACT_DISCH_DATE_KEY ON FACT_ENCOUNTERS(Discharge_Date_Key);
CREATE INDEX IDX_FACT_DIAG_KEY ON FACT_ENCOUNTERS(Diagnosis_Key);
CREATE INDEX IDX_FACT_ADM_TYPE_KEY ON FACT_ENCOUNTERS(Admission_Type_Key);

-- Filter indexes for KPI calculations
CREATE INDEX IDX_FACT_READM_ELIGIBLE ON FACT_ENCOUNTERS(Is_Eligible_Index, Readmission_Flag);
