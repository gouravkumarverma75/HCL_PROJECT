-- ============================================================================
-- SCRIPT: 02_create_dimensions.sql
-- PROJECT: Patient Readmission Analysis - 30-Day Hospital Readmission
-- RDBMS: Oracle Database 12c / 19c / 21c / 23c Compatible
-- AUTHOR: Senior Oracle SQL Developer & Data Engineer
-- DESCRIPTION: Creates Dimension tables for the Healthcare Star Schema.
-- ============================================================================

-- Clean up existing objects if present
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_PATIENT CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_DATE CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_DIAGNOSIS CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_ADMISSION_TYPE CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

-- ----------------------------------------------------------------------------
-- 1. DIM_PATIENT
-- Stores anonymized patient demographic profiles.
-- ----------------------------------------------------------------------------
CREATE TABLE DIM_PATIENT (
    Patient_Key       NUMBER(10)      NOT NULL,
    Patient_ID        VARCHAR2(30)    NOT NULL,
    Age               NUMBER(3)       DEFAULT 0,
    Age_Group         VARCHAR2(20)    NOT NULL,
    Gender            VARCHAR2(20)    NOT NULL,
    Race              VARCHAR2(50)    DEFAULT 'Other/Unknown',
    Created_Timestamp TIMESTAMP       DEFAULT SYSTIMESTAMP,
    CONSTRAINT PK_DIM_PATIENT PRIMARY KEY (Patient_Key),
    CONSTRAINT UQ_DIM_PATIENT_ID UNIQUE (Patient_ID),
    CONSTRAINT CK_PATIENT_AGE_GROUP CHECK (Age_Group IN ('0-30', '31-50', '51-70', '71+', 'Unknown')),
    CONSTRAINT CK_PATIENT_GENDER CHECK (Gender IN ('Male', 'Female', 'Unknown/Invalid'))
);

COMMENT ON TABLE DIM_PATIENT IS 'Dimension table storing patient demographic attributes.';
COMMENT ON COLUMN DIM_PATIENT.Patient_Key IS 'Surrogate primary key for patient.';
COMMENT ON COLUMN DIM_PATIENT.Patient_ID IS 'De-identified patient business identifier.';
COMMENT ON COLUMN DIM_PATIENT.Age_Group IS 'Standardized age cohort: 0-30, 31-50, 51-70, 71+.';

-- Indexes on frequently filtered demographic columns
CREATE INDEX IDX_DIM_PATIENT_AGE_GRP ON DIM_PATIENT(Age_Group);
CREATE INDEX IDX_DIM_PATIENT_GENDER ON DIM_PATIENT(Gender);
CREATE INDEX IDX_DIM_PATIENT_RACE ON DIM_PATIENT(Race);

-- ----------------------------------------------------------------------------
-- 2. DIM_DATE
-- Standard enterprise calendar dimension table.
-- ----------------------------------------------------------------------------
CREATE TABLE DIM_DATE (
    Date_Key          NUMBER(8)       NOT NULL,  -- Format: YYYYMMDD
    Full_Date         DATE            NOT NULL,
    Day               NUMBER(2)       NOT NULL,
    Month             NUMBER(2)       NOT NULL,
    Month_Name        VARCHAR2(20)    NOT NULL,
    Quarter           NUMBER(1)       NOT NULL,
    Year              NUMBER(4)       NOT NULL,
    CONSTRAINT PK_DIM_DATE PRIMARY KEY (Date_Key),
    CONSTRAINT UQ_DIM_DATE_FULL UNIQUE (Full_Date),
    CONSTRAINT CK_DIM_DATE_MONTH CHECK (Month BETWEEN 1 AND 12),
    CONSTRAINT CK_DIM_DATE_QUARTER CHECK (Quarter BETWEEN 1 AND 4)
);

COMMENT ON TABLE DIM_DATE IS 'Enterprise date dimension supporting time intelligence and trend analytics.';
COMMENT ON COLUMN DIM_DATE.Date_Key IS 'Integer date key formatted as YYYYMMDD.';

CREATE INDEX IDX_DIM_DATE_YEAR_MONTH ON DIM_DATE(Year, Month);

-- ----------------------------------------------------------------------------
-- 3. DIM_DIAGNOSIS
-- Stores clinical ICD-9 diagnostic categorization.
-- ----------------------------------------------------------------------------
CREATE TABLE DIM_DIAGNOSIS (
    Diagnosis_Key       NUMBER(10)     NOT NULL,
    Primary_Diagnosis   VARCHAR2(100)  NOT NULL,
    Secondary_Diagnosis VARCHAR2(100)  DEFAULT 'None',
    CONSTRAINT PK_DIM_DIAGNOSIS PRIMARY KEY (Diagnosis_Key),
    CONSTRAINT UQ_DIM_DIAG_COMBO UNIQUE (Primary_Diagnosis, Secondary_Diagnosis)
);

COMMENT ON TABLE DIM_DIAGNOSIS IS 'Dimension table storing primary and secondary clinical diagnosis categories.';
CREATE INDEX IDX_DIM_DIAG_PRIMARY ON DIM_DIAGNOSIS(Primary_Diagnosis);

-- ----------------------------------------------------------------------------
-- 4. DIM_ADMISSION_TYPE
-- Stores hospital admission channels (Emergency, Urgent, Elective, etc.).
-- ----------------------------------------------------------------------------
CREATE TABLE DIM_ADMISSION_TYPE (
    Admission_Type_Key NUMBER(5)       NOT NULL,
    Admission_Type     VARCHAR2(100)   NOT NULL,
    CONSTRAINT PK_DIM_ADMISSION_TYPE PRIMARY KEY (Admission_Type_Key),
    CONSTRAINT UQ_DIM_ADMISSION_TYPE UNIQUE (Admission_Type)
);

COMMENT ON TABLE DIM_ADMISSION_TYPE IS 'Dimension table mapping inpatient admission classifications.';
