-- ============================================================================
-- SCRIPT: 06_kpi_queries.sql
-- PROJECT: Patient Readmission Analysis - 30-Day Hospital Readmission
-- RDBMS: Oracle Database 12c / 19c / 21c / 23c Compatible
-- AUTHOR: Senior Oracle SQL Developer & Data Analyst
-- DESCRIPTION: Implements the 10 core business and clinical analytical queries
--              for hospital management reporting and cross-validation with Python.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- QUERY 1: TOTAL UNIQUE PATIENTS
-- Description: Measures the distinct patient cohort served by the health system.
-- ----------------------------------------------------------------------------
PROMPT --- 1. Total Unique Patients ---
SELECT 
    COUNT(DISTINCT Patient_Key) AS Total_Unique_Patients,
    COUNT(DISTINCT Patient_ID)  AS Total_Unique_Patient_IDs
FROM DIM_PATIENT;


-- ----------------------------------------------------------------------------
-- QUERY 2: TOTAL HOSPITAL ENCOUNTERS
-- Description: Measures total inpatient encounter volume across the study period.
-- ----------------------------------------------------------------------------
PROMPT --- 2. Total Hospital Encounters ---
SELECT 
    COUNT(Encounter_ID) AS Total_Hospital_Encounters,
    SUM(CASE WHEN Is_Eligible_Index = 1 THEN 1 ELSE 0 END) AS Eligible_Index_Encounters,
    SUM(CASE WHEN Is_Eligible_Index = 0 THEN 1 ELSE 0 END) AS CMS_Excluded_Encounters
FROM FACT_ENCOUNTERS;


-- ----------------------------------------------------------------------------
-- QUERY 3: TOTAL READMISSIONS (<= 30 DAYS)
-- Description: Total eligible encounters followed by an unplanned readmission within 30 days.
-- ----------------------------------------------------------------------------
PROMPT --- 3. Total 30-Day Readmissions ---
SELECT 
    COUNT(Encounter_ID) AS Total_30Day_Readmissions
FROM FACT_ENCOUNTERS
WHERE Is_Eligible_Index = 1
  AND Readmission_Flag = 1;


-- ----------------------------------------------------------------------------
-- QUERY 4: 30-DAY HOSPITAL READMISSION RATE (%)
-- Description: Official CMS HRRP benchmark readmission rate formula.
-- Formula: (Eligible Encounters with Readmission <= 30d / Total Eligible Encounters) * 100
-- ----------------------------------------------------------------------------
PROMPT --- 4. 30-Day Readmission Rate ---
SELECT 
    SUM(CASE WHEN Is_Eligible_Index = 1 AND Readmission_Flag = 1 THEN 1 ELSE 0 END) AS Readmission_Numerator,
    SUM(CASE WHEN Is_Eligible_Index = 1 THEN 1 ELSE 0 END)                         AS Eligible_Denominator,
    ROUND(
        (SUM(CASE WHEN Is_Eligible_Index = 1 AND Readmission_Flag = 1 THEN 1 ELSE 0 END) / 
         NULLIF(SUM(CASE WHEN Is_Eligible_Index = 1 THEN 1 ELSE 0 END), 0)) * 100, 
        2
    ) AS Readmission_Rate_Pct
FROM FACT_ENCOUNTERS;


-- ----------------------------------------------------------------------------
-- QUERY 5: READMISSION RATE BY AGE GROUP
-- Description: Evaluates readmission vulnerability across demographic cohorts:
--              0-30, 31-50, 51-70, and 71+.
-- ----------------------------------------------------------------------------
PROMPT --- 5. Readmission Rate by Age Group ---
SELECT 
    p.Age_Group,
    COUNT(f.Encounter_ID)                                     AS Total_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END) AS Eligible_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) AS Readmissions_30d,
    ROUND(
        (SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) / 
         NULLIF(SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END), 0)) * 100, 
        2
    ) AS Readmission_Rate_Pct,
    ROUND(AVG(f.Length_Of_Stay), 2)                           AS Avg_Length_Of_Stay
FROM FACT_ENCOUNTERS f
INNER JOIN DIM_PATIENT p ON f.Patient_Key = p.Patient_Key
GROUP BY p.Age_Group
ORDER BY Readmission_Rate_Pct DESC;


-- ----------------------------------------------------------------------------
-- QUERY 6: READMISSION RATE BY PRIMARY DIAGNOSIS CATEGORY
-- Description: Ranks clinical specialties and primary diagnosis groupings by readmission risk.
-- ----------------------------------------------------------------------------
PROMPT --- 6. Readmission Rate by Primary Diagnosis ---
SELECT 
    d.Primary_Diagnosis,
    COUNT(f.Encounter_ID)                                     AS Total_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END) AS Eligible_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) AS Readmissions_30d,
    ROUND(
        (SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) / 
         NULLIF(SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END), 0)) * 100, 
        2
    ) AS Readmission_Rate_Pct,
    ROUND(AVG(f.Length_Of_Stay), 2)                           AS Avg_Length_Of_Stay
FROM FACT_ENCOUNTERS f
INNER JOIN DIM_DIAGNOSIS d ON f.Diagnosis_Key = d.Diagnosis_Key
GROUP BY d.Primary_Diagnosis
ORDER BY Readmission_Rate_Pct DESC;


-- ----------------------------------------------------------------------------
-- QUERY 7: AVERAGE LENGTH OF STAY (OVERALL & READMISSION VS NON-READMISSION)
-- Description: Analyzes hospital bed utilization and duration differences.
-- ----------------------------------------------------------------------------
PROMPT --- 7. Average Length of Stay ---
SELECT 
    ROUND(AVG(Length_Of_Stay), 2) AS Overall_Avg_Length_Of_Stay,
    ROUND(AVG(CASE WHEN Readmission_Flag = 1 THEN Length_Of_Stay END), 2) AS Avg_LOS_Readmitted_Patients,
    ROUND(AVG(CASE WHEN Readmission_Flag = 0 THEN Length_Of_Stay END), 2) AS Avg_LOS_NonReadmitted_Patients,
    ROUND(MEDIAN(Length_Of_Stay), 1) AS Median_Length_Of_Stay,
    MIN(Length_Of_Stay) AS Min_Length_Of_Stay,
    MAX(Length_Of_Stay) AS Max_Length_Of_Stay
FROM FACT_ENCOUNTERS
WHERE Is_Eligible_Index = 1;


-- ----------------------------------------------------------------------------
-- QUERY 8: PATIENTS WITH MULTIPLE ADMISSIONS (UTILIZATION ANALYSIS)
-- Description: Quantifies single-visit vs repeat-visit patient cohorts and percentage.
-- ----------------------------------------------------------------------------
PROMPT --- 8. Patients with Multiple Admissions ---
WITH PatientAdmissionCounts AS (
    SELECT 
        Patient_Key,
        COUNT(Encounter_ID) AS Visit_Count
    FROM FACT_ENCOUNTERS
    GROUP BY Patient_Key
)
SELECT 
    COUNT(Patient_Key) AS Total_Patients,
    SUM(CASE WHEN Visit_Count = 1 THEN 1 ELSE 0 END)  AS Single_Admission_Patients,
    SUM(CASE WHEN Visit_Count > 1 THEN 1 ELSE 0 END)  AS Multi_Admission_Patients,
    ROUND(
        (SUM(CASE WHEN Visit_Count > 1 THEN 1 ELSE 0 END) / COUNT(Patient_Key)) * 100, 
        2
    ) AS Multi_Admission_Patient_Pct,
    ROUND(AVG(Visit_Count), 2)                        AS Avg_Visits_Per_Patient,
    MAX(Visit_Count)                                  AS Max_Visits_By_Single_Patient
FROM PatientAdmissionCounts;


-- ----------------------------------------------------------------------------
-- QUERY 9: MONTHLY READMISSION TRENDS
-- Description: Longitudinal monthly trend showing volume, readmissions, and monthly rate.
-- ----------------------------------------------------------------------------
PROMPT --- 9. Monthly Readmission Trends ---
SELECT 
    d.Year,
    d.Month,
    d.Month_Name,
    COUNT(f.Encounter_ID)                                     AS Monthly_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END) AS Eligible_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) AS Readmissions_30d,
    ROUND(
        (SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) / 
         NULLIF(SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END), 0)) * 100, 
        2
    ) AS Readmission_Rate_Pct
FROM FACT_ENCOUNTERS f
INNER JOIN DIM_DATE d ON f.Admission_Date_Key = d.Date_Key
GROUP BY d.Year, d.Month, d.Month_Name
ORDER BY d.Year ASC, d.Month ASC;


-- ----------------------------------------------------------------------------
-- QUERY 10: TOP 10 DIAGNOSES ASSOCIATED WITH READMISSIONS (BY VOLUME)
-- Description: Identifies the clinical diagnosis combinations generating the largest
--              absolute volume of readmissions for resource planning.
-- ----------------------------------------------------------------------------
PROMPT --- 10. Top Diagnoses Associated with Readmissions (By Volume) ---
SELECT 
    d.Primary_Diagnosis,
    d.Secondary_Diagnosis,
    COUNT(f.Encounter_ID)                                                                 AS Total_Encounters,
    SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) AS Readmissions_30d,
    ROUND(
        (SUM(CASE WHEN f.Is_Eligible_Index = 1 AND f.Readmission_Flag = 1 THEN 1 ELSE 0 END) / 
         NULLIF(SUM(CASE WHEN f.Is_Eligible_Index = 1 THEN 1 ELSE 0 END), 0)) * 100, 
        2
    ) AS Readmission_Rate_Pct
FROM FACT_ENCOUNTERS f
INNER JOIN DIM_DIAGNOSIS d ON f.Diagnosis_Key = d.Diagnosis_Key
WHERE f.Is_Eligible_Index = 1
GROUP BY d.Primary_Diagnosis, d.Secondary_Diagnosis
ORDER BY Readmissions_30d DESC
FETCH FIRST 10 ROWS ONLY;
