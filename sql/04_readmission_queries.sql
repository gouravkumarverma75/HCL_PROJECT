-- ============================================================================
-- SCRIPT: 04_readmission_queries.sql
-- PROJECT: Patient Readmission Analysis - 30-Day Hospital Readmission
-- RDBMS: Oracle Database 12c / 19c / 21c / 23c Compatible
-- AUTHOR: Senior Oracle SQL Developer & Data Engineer
-- DESCRIPTION: Implements the core 30-day hospital readmission detection
--              using Oracle SQL SELF JOINS, boundary filters, transfer handling,
--              multi-encounter resolution, and window analytic alternatives.
-- ============================================================================

-- ============================================================================
-- 1. PRIMARY SQL SELF JOIN: IDENTIFY 30-DAY READMISSIONS
-- ============================================================================
-- Requirements:
--   a) Join FACT_ENCOUNTERS with itself on Patient_Key.
--   b) Exclude identical encounters (e1.Encounter_ID != e2.Encounter_ID).
--   c) Compare e1.Discharge_Date with e2.Admission_Date.
--   d) Window: (e2.Admission_Date - e1.Discharge_Date) BETWEEN 0 AND 30.
--   e) Exclude CMS ineligible index discharges (e1.Is_Eligible_Index = 1).
--   f) Resolve multiple admissions in window using ROW_NUMBER() so each
--      index encounter links only to its immediate next readmission.
-- ============================================================================

WITH RankedSelfJoin AS (
    SELECT 
        e1.Encounter_ID                     AS Index_Encounter_ID,
        e1.Patient_Key,
        p.Patient_ID,
        p.Age_Group,
        p.Gender,
        e1.Admission_Date                   AS Index_Admission_Date,
        e1.Discharge_Date                   AS Index_Discharge_Date,
        e1.Length_Of_Stay                   AS Index_LOS,
        d1.Primary_Diagnosis                AS Index_Diagnosis,
        a1.Admission_Type                   AS Index_Admission_Type,
        
        -- Readmission Encounter Attributes
        e2.Encounter_ID                     AS Readmission_Encounter_ID,
        e2.Admission_Date                   AS Readmission_Admission_Date,
        e2.Discharge_Date                   AS Readmission_Discharge_Date,
        d2.Primary_Diagnosis                AS Readmission_Diagnosis,
        a2.Admission_Type                   AS Readmission_Admission_Type,
        
        -- Day Difference Calculation
        ROUND(e2.Admission_Date - e1.Discharge_Date) AS Days_To_Readmission,
        
        -- Rank subsequent admissions to select the immediate first readmission
        ROW_NUMBER() OVER (
            PARTITION BY e1.Encounter_ID 
            ORDER BY e2.Admission_Date ASC, e2.Encounter_ID ASC
        ) AS Readmission_Rank
        
    FROM FACT_ENCOUNTERS e1
    -- SELF JOIN on Patient_Key
    INNER JOIN FACT_ENCOUNTERS e2
        ON  e1.Patient_Key = e2.Patient_Key
        AND e1.Encounter_ID != e2.Encounter_ID
        AND e2.Admission_Date >= e1.Discharge_Date
        AND e2.Admission_Date <= (e1.Discharge_Date + 30)
        
    -- Dimension Joins for Clinical Context
    INNER JOIN DIM_PATIENT p 
        ON e1.Patient_Key = p.Patient_Key
    INNER JOIN DIM_DIAGNOSIS d1 
        ON e1.Diagnosis_Key = d1.Diagnosis_Key
    INNER JOIN DIM_DIAGNOSIS d2 
        ON e2.Diagnosis_Key = d2.Diagnosis_Key
    INNER JOIN DIM_ADMISSION_TYPE a1 
        ON e1.Admission_Type_Key = a1.Admission_Type_Key
    INNER JOIN DIM_ADMISSION_TYPE a2 
        ON e2.Admission_Type_Key = a2.Admission_Type_Key
        
    WHERE e1.Is_Eligible_Index = 1
      -- Avoid counting acute short-term hospital transfers as readmissions
      AND NOT (e1.Admission_Type_Key = 2 AND (e2.Admission_Date - e1.Discharge_Date) = 0)
)
SELECT 
    Index_Encounter_ID,
    Patient_ID,
    Age_Group,
    Gender,
    TO_CHAR(Index_Admission_Date, 'YYYY-MM-DD')     AS Index_Adm_Date,
    TO_CHAR(Index_Discharge_Date, 'YYYY-MM-DD')     AS Index_Disch_Date,
    Index_LOS,
    Index_Diagnosis,
    Readmission_Encounter_ID,
    TO_CHAR(Readmission_Admission_Date, 'YYYY-MM-DD') AS Readm_Adm_Date,
    Days_To_Readmission,
    Readmission_Diagnosis,
    Readmission_Admission_Type,
    1 AS Readmission_30_Days_Flag
FROM RankedSelfJoin
WHERE Readmission_Rank = 1
ORDER BY Index_Encounter_ID ASC;


-- ============================================================================
-- 2. ALTERNATIVE SELF JOIN: USING NOT EXISTS (NO DUPLICATE MULTI-WINDOW ADMISSIONS)
-- Demonstrates pure ANSI SQL relational algebra without window ranking functions.
-- ============================================================================
SELECT 
    e1.Encounter_ID                                 AS Index_Encounter_ID,
    p.Patient_ID,
    TO_CHAR(e1.Admission_Date, 'YYYY-MM-DD')         AS Index_Adm_Date,
    TO_CHAR(e1.Discharge_Date, 'YYYY-MM-DD')         AS Index_Disch_Date,
    e2.Encounter_ID                                 AS Next_Encounter_ID,
    TO_CHAR(e2.Admission_Date, 'YYYY-MM-DD')         AS Next_Adm_Date,
    ROUND(e2.Admission_Date - e1.Discharge_Date)    AS Days_Between_Visits,
    CASE 
        WHEN (e2.Admission_Date - e1.Discharge_Date) BETWEEN 0 AND 30 THEN 1 
        ELSE 0 
    END AS Readmission_Flag
FROM FACT_ENCOUNTERS e1
INNER JOIN FACT_ENCOUNTERS e2
    ON  e1.Patient_Key = e2.Patient_Key
    AND e1.Encounter_ID != e2.Encounter_ID
    AND e2.Admission_Date >= e1.Discharge_Date
    AND e2.Admission_Date <= (e1.Discharge_Date + 30)
INNER JOIN DIM_PATIENT p 
    ON e1.Patient_Key = p.Patient_Key
WHERE e1.Is_Eligible_Index = 1
  -- Ensure e2 is strictly the FIRST subsequent admission (no intermediate encounter exists)
  AND NOT EXISTS (
      SELECT 1 
      FROM FACT_ENCOUNTERS e3
      WHERE e3.Patient_Key = e1.Patient_Key
        AND e3.Encounter_ID NOT IN (e1.Encounter_ID, e2.Encounter_ID)
        AND e3.Admission_Date >= e1.Discharge_Date
        AND e3.Admission_Date < e2.Admission_Date
  )
ORDER BY e1.Encounter_ID;


-- ============================================================================
-- 3. MODERN ORACLE ANALYTIC FUNCTION: LEAD() ALTERNATIVE
-- Highly optimized Oracle windowing function across partitioned patient history.
-- ============================================================================
WITH ChronologicalEncounters AS (
    SELECT 
        e.Encounter_ID,
        e.Patient_Key,
        p.Patient_ID,
        e.Admission_Date,
        e.Discharge_Date,
        e.Length_Of_Stay,
        e.Diagnosis_Key,
        e.Admission_Type_Key,
        e.Is_Eligible_Index,
        
        -- Lead function fetches immediate next encounter for that patient
        LEAD(e.Encounter_ID) OVER (
            PARTITION BY e.Patient_Key 
            ORDER BY e.Admission_Date ASC, e.Encounter_ID ASC
        ) AS Next_Encounter_ID,
        
        LEAD(e.Admission_Date) OVER (
            PARTITION BY e.Patient_Key 
            ORDER BY e.Admission_Date ASC, e.Encounter_ID ASC
        ) AS Next_Admission_Date
        
    FROM FACT_ENCOUNTERS e
    JOIN DIM_PATIENT p ON e.Patient_Key = p.Patient_Key
)
SELECT 
    Encounter_ID,
    Patient_ID,
    TO_CHAR(Admission_Date, 'YYYY-MM-DD')       AS Adm_Date,
    TO_CHAR(Discharge_Date, 'YYYY-MM-DD')       AS Disch_Date,
    Next_Encounter_ID,
    TO_CHAR(Next_Admission_Date, 'YYYY-MM-DD')  AS Next_Adm_Date,
    ROUND(Next_Admission_Date - Discharge_Date) AS Days_To_Next_Adm,
    CASE 
        WHEN Is_Eligible_Index = 1 
         AND (Next_Admission_Date - Discharge_Date) BETWEEN 0 AND 30 THEN 1
        ELSE 0 
    END AS Computed_Readmission_Flag,
    CASE 
        WHEN Is_Eligible_Index = 0 THEN 'Ineligible (Mortality/Hospice)'
        WHEN Next_Admission_Date IS NULL THEN 'No Subsequent Admission'
        WHEN (Next_Admission_Date - Discharge_Date) BETWEEN 0 AND 30 THEN 'Readmitted <= 30 Days'
        ELSE 'Readmitted > 30 Days'
    END AS Computed_Readmission_Category
FROM ChronologicalEncounters
ORDER BY Encounter_ID;
