-- ============================================================================
-- SCRIPT: 05_create_views.sql
-- PROJECT: Patient Readmission Analysis - 30-Day Hospital Readmission
-- RDBMS: Oracle Database 12c / 19c / 21c / 23c Compatible
-- AUTHOR: Senior Oracle SQL Developer & Power BI Developer
-- DESCRIPTION: Creates production SQL views designed for direct connection
--              and high performance in Power BI Desktop & Power BI Service.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- VIEW 1: VW_READMISSION_FACT_POWERBI
-- Primary denormalized analytical dataset for Power BI data model.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_READMISSION_FACT_POWERBI AS
SELECT 
    f.Encounter_ID,
    f.Patient_Key,
    p.Patient_ID,
    p.Age,
    p.Age_Group,
    p.Gender,
    p.Race,
    
    -- Temporal attributes
    f.Admission_Date_Key,
    f.Discharge_Date_Key,
    f.Admission_Date,
    f.Discharge_Date,
    d_adm.Year                 AS Admission_Year,
    d_adm.Quarter              AS Admission_Quarter,
    d_adm.Month                AS Admission_Month_Num,
    d_adm.Month_Name           AS Admission_Month_Name,
    TO_CHAR(f.Admission_Date, 'YYYY-MM') AS Admission_Year_Month,
    
    -- Clinical attributes
    diag.Primary_Diagnosis,
    diag.Secondary_Diagnosis,
    adm_t.Admission_Type,
    f.Length_Of_Stay,
    CASE 
        WHEN f.Length_Of_Stay <= 2 THEN 'Short (1-2 Days)'
        WHEN f.Length_Of_Stay <= 5 THEN 'Moderate (3-5 Days)'
        WHEN f.Length_Of_Stay <= 10 THEN 'Extended (6-10 Days)'
        ELSE 'Prolonged (11+ Days)'
    END AS LOS_Category,
    
    -- Readmission flags & metrics
    f.Is_Eligible_Index,
    f.Readmission_Flag,
    f.Days_To_Next_Admission,
    f.Readmission_Category,
    
    -- Intensity measures
    f.Num_Medications,
    f.Num_Lab_Procedures,
    f.Num_Procedures,
    CASE WHEN f.Num_Medications >= 15 THEN 1 ELSE 0 END AS Polypharmacy_Flag

FROM FACT_ENCOUNTERS f
INNER JOIN DIM_PATIENT p 
    ON f.Patient_Key = p.Patient_Key
INNER JOIN DIM_DATE d_adm 
    ON f.Admission_Date_Key = d_adm.Date_Key
INNER JOIN DIM_DIAGNOSIS diag 
    ON f.Diagnosis_Key = diag.Diagnosis_Key
INNER JOIN DIM_ADMISSION_TYPE adm_t 
    ON f.Admission_Type_Key = adm_t.Admission_Type_Key;

COMMENT ON TABLE VW_READMISSION_FACT_POWERBI IS 'Power BI primary denormalized view linking encounters, patients, dates, and diagnoses.';


-- ----------------------------------------------------------------------------
-- VIEW 2: VW_KPI_EXECUTIVE_SUMMARY
-- Executive scorecard metrics for Page 1 of the Power BI Dashboard.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_KPI_EXECUTIVE_SUMMARY AS
WITH BaseMetrics AS (
    SELECT 
        COUNT(DISTINCT Patient_Key)                               AS Total_Patients,
        COUNT(Encounter_ID)                                       AS Total_Encounters,
        SUM(CASE WHEN Is_Eligible_Index = 1 THEN 1 ELSE 0 END)   AS Total_Eligible_Encounters,
        SUM(CASE WHEN Is_Eligible_Index = 1 AND Readmission_Flag = 1 THEN 1 ELSE 0 END) AS Total_Readmissions_30d,
        ROUND(AVG(Length_Of_Stay), 2)                            AS Avg_Length_Of_Stay,
        ROUND(AVG(Num_Medications), 2)                           AS Avg_Medications_Per_Visit
    FROM FACT_ENCOUNTERS
),
RepeatPatients AS (
    SELECT COUNT(*) AS Patients_With_Multiple_Visits
    FROM (
        SELECT Patient_Key 
        FROM FACT_ENCOUNTERS 
        GROUP BY Patient_Key 
        HAVING COUNT(Encounter_ID) > 1
    )
)
SELECT 
    b.Total_Patients,
    b.Total_Encounters,
    b.Total_Eligible_Encounters,
    b.Total_Readmissions_30d,
    ROUND((b.Total_Readmissions_30d / NULLIF(b.Total_Eligible_Encounters, 0)) * 100, 2) AS Readmission_Rate_Pct,
    b.Avg_Length_Of_Stay,
    b.Avg_Medications_Per_Visit,
    r.Patients_With_Multiple_Visits,
    ROUND((r.Patients_With_Multiple_Visits / NULLIF(b.Total_Patients, 0)) * 100, 2) AS Multi_Visit_Patient_Pct
FROM BaseMetrics b
CROSS JOIN RepeatPatients r;


-- ----------------------------------------------------------------------------
-- VIEW 3: VW_READMISSION_BY_AGE_GROUP
-- Pre-aggregated demographic distribution and readmission benchmark.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_READMISSION_BY_AGE_GROUP AS
SELECT 
    p.Age_Group,
    COUNT(f.Encounter_ID)                                     AS Total_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END) AS Eligible_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) AS Readmissions_30d,
    ROUND(
        (SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) / 
         NULLIF(SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END), 0)) * 100, 2
    ) AS Readmission_Rate_Pct,
    ROUND(AVG(f.Length_Of_Stay), 2)                           AS Avg_Length_Of_Stay
FROM FACT_ENCOUNTERS f
INNER JOIN DIM_PATIENT p ON f.Patient_Key = p.Patient_Key
GROUP BY p.Age_Group;


-- ----------------------------------------------------------------------------
-- VIEW 4: VW_READMISSION_BY_DIAGNOSIS
-- Pre-aggregated clinical diagnosis readmission benchmark.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_READMISSION_BY_DIAGNOSIS AS
SELECT 
    d.Primary_Diagnosis,
    COUNT(f.Encounter_ID)                                     AS Total_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END) AS Eligible_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) AS Readmissions_30d,
    ROUND(
        (SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) / 
         NULLIF(SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END), 0)) * 100, 2
    ) AS Readmission_Rate_Pct,
    ROUND(AVG(f.Length_Of_Stay), 2)                           AS Avg_Length_Of_Stay
FROM FACT_ENCOUNTERS f
INNER JOIN DIM_DIAGNOSIS d ON f.Diagnosis_Key = d.Diagnosis_Key
GROUP BY d.Primary_Diagnosis;


-- ----------------------------------------------------------------------------
-- VIEW 5: VW_MONTHLY_READMISSION_TREND
-- Monthly longitudinal trend of admissions, readmissions, and rates.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_MONTHLY_READMISSION_TREND AS
SELECT 
    d.Year,
    d.Month,
    d.Month_Name,
    TO_CHAR(d.Full_Date, 'YYYY-MM')                           AS Year_Month,
    COUNT(f.Encounter_ID)                                     AS Total_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END) AS Eligible_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) AS Readmissions_30d,
    ROUND(
        (SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) / 
         NULLIF(SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END), 0)) * 100, 2
    ) AS Readmission_Rate_Pct
FROM FACT_ENCOUNTERS f
INNER JOIN DIM_DATE d ON f.Admission_Date_Key = d.Date_Key
GROUP BY d.Year, d.Month, d.Month_Name, TO_CHAR(d.Full_Date, 'YYYY-MM');


-- ----------------------------------------------------------------------------
-- VIEW 6: VW_DATA_QUALITY_AUDIT
-- Data governance audit summary for Page 4 of the Power BI Dashboard.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_DATA_QUALITY_AUDIT AS
SELECT 
    'Total Raw Encounters' AS Metric_Name,
    COUNT(*) AS Metric_Value,
    'Encounter volume baseline' AS Audit_Note
FROM FACT_ENCOUNTERS
UNION ALL
SELECT 
    'CMS Excluded In-Hospital Mortalities',
    COUNT(*),
    'Discharge disposition indicates patient expired; ineligible for readmission'
FROM FACT_ENCOUNTERS
WHERE Is_Eligible_Index = 0 AND Readmission_Category LIKE '%Expired%'
UNION ALL
SELECT 
    'CMS Excluded Hospice Discharges',
    COUNT(*),
    'Palliative hospice discharges excluded per CMS HRRP guidelines'
FROM FACT_ENCOUNTERS
WHERE Is_Eligible_Index = 0 AND Readmission_Category LIKE '%Hospice%'
UNION ALL
SELECT 
    'Eligible Index Admissions Evaluated',
    COUNT(*),
    'Meets all CMS eligibility criteria for 30-day follow-up window'
FROM FACT_ENCOUNTERS
WHERE Is_Eligible_Index = 1
UNION ALL
SELECT 
    'Encounter Records with Missing Demographics',
    COUNT(*),
    'Audits encounters linked to unknown patient demographic records'
FROM FACT_ENCOUNTERS f
JOIN DIM_PATIENT p ON f.Patient_Key = p.Patient_Key
WHERE p.Gender = 'Unknown/Invalid' OR p.Age_Group = 'Unknown';
