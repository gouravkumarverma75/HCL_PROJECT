"""
Script: generate_visualizations.py
Author: Senior Data Analyst & Power BI Developer
Project: Patient Readmission Analysis - 30-Day Hospital Readmission

Description:
    Generates healthcare-themed charts and visual analytics saved to figures/
    for inclusion in reports, Jupyter notebooks, and dashboard documentation.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Configure styling
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'Helvetica, Arial, DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#CBD5E1'
plt.rcParams['axes.linewidth'] = 0.8

# Healthcare color palette
NAVY = '#1E3A8A'
TEAL = '#0D9488'
LIGHT_TEAL = '#2DD4BF'
SLATE = '#64748B'
LIGHT_BG = '#F8FAFC'
CORAL = '#E11D48'
AMBER = '#D97706'


def generate_all_charts():
    os.makedirs('figures', exist_ok=True)
    df = pd.read_csv('data/processed/diabetic_data_cleaned.csv', low_memory=False)
    df_temp = pd.read_csv('data/processed/hospital_encounters_cleaned.csv', low_memory=False)
    
    eligible_df = df[df['is_eligible_index_encounter'] == 1]
    
    # -------------------------------------------------------------
    # 1. Donut Chart: Readmission vs Non-Readmission
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7, 7), facecolor='white')
    readm_counts = eligible_df['readmitted_30_days'].value_counts()
    labels = ['Not Readmitted\n(<=30d)', '30-Day Readmission']
    colors = [NAVY, CORAL]
    sizes = [readm_counts[0], readm_counts[1]]
    
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, autopct='%1.1f%%',
        startangle=140, colors=colors, pctdistance=0.75,
        textprops={'fontsize': 12, 'weight': 'bold'},
        wedgeprops=dict(width=0.45, edgecolor='white', linewidth=2)
    )
    plt.setp(autotexts, size=13, weight="bold", color="white")
    
    # Center circle annotation
    total_eligible = len(eligible_df)
    rate = (readm_counts[1] / total_eligible) * 100
    ax.text(0, 0, f"Total Eligible\n{total_eligible:,}\n\nRate: {rate:.1f}%", 
            ha='center', va='center', fontsize=12, fontweight='bold', color=NAVY)
    
    ax.set_title("30-Day Hospital Readmission Rate\n(Eligible Index Discharges)", 
                 fontsize=15, fontweight='bold', pad=20, color=NAVY)
    plt.tight_layout()
    plt.savefig('figures/01_readmission_donut.png', dpi=300)
    plt.close()
    print("  Generated figures/01_readmission_donut.png")

    # -------------------------------------------------------------
    # 2. Readmission Rate by Age Group
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8, 5), facecolor='white')
    age_order = ['0-30', '31-50', '51-70', '71+']
    age_stats = eligible_df.groupby('age_group')['readmitted_30_days'].agg(
        rate=lambda s: s.mean() * 100,
        count='count'
    ).reindex(age_order).reset_index()
    
    bars = ax.bar(age_stats['age_group'], age_stats['rate'], color=TEAL, width=0.55, edgecolor=NAVY, linewidth=1)
    
    # Highlight highest age group
    max_idx = age_stats['rate'].argmax()
    bars[max_idx].set_color(NAVY)
    
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f"{height:.2f}%",
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 4), textcoords="offset points",
                    ha='center', va='bottom', fontsize=11, fontweight='bold', color=NAVY)
                    
    ax.set_ylim(0, 16)
    ax.set_title("30-Day Readmission Rate by Patient Age Group", fontsize=14, fontweight='bold', pad=15, color=NAVY)
    ax.set_xlabel("Age Cohort (Years)", fontsize=11, fontweight='bold', color=SLATE)
    ax.set_ylabel("Readmission Rate (%)", fontsize=11, fontweight='bold', color=SLATE)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    plt.savefig('figures/02_readmission_by_age.png', dpi=300)
    plt.close()
    print("  Generated figures/02_readmission_by_age.png")

    # -------------------------------------------------------------
    # 3. Readmission Rate by Primary Diagnosis Category
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='white')
    diag_stats = eligible_df.groupby('primary_diagnosis_category')['readmitted_30_days'].agg(
        rate=lambda s: s.mean() * 100,
        count='count'
    ).reset_index().sort_values(by='rate', ascending=True)
    
    # Filter out missing/unknown for presentation
    diag_stats = diag_stats[diag_stats['primary_diagnosis_category'] != 'Missing / Unknown']
    
    bars = ax.barh(diag_stats['primary_diagnosis_category'], diag_stats['rate'], color=NAVY, height=0.6)
    # Highlight top 2 in coral/teal
    bars[-1].set_color(CORAL)
    bars[-2].set_color(AMBER)
    
    for bar in bars:
        width = bar.get_width()
        ax.annotate(f"{width:.2f}%",
                    xy=(width, bar.get_y() + bar.get_height() / 2),
                    xytext=(6, 0), textcoords="offset points",
                    ha='left', va='center', fontsize=10, fontweight='bold', color=NAVY)
                    
    ax.set_xlim(0, 16)
    ax.set_title("30-Day Readmission Rate by Primary Clinical Diagnosis", fontsize=14, fontweight='bold', pad=15, color=NAVY)
    ax.set_xlabel("Readmission Rate (%)", fontsize=11, fontweight='bold', color=SLATE)
    ax.set_ylabel("Clinical Diagnostic Category", fontsize=11, fontweight='bold', color=SLATE)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    plt.savefig('figures/03_readmission_by_diagnosis.png', dpi=300)
    plt.close()
    print("  Generated figures/03_readmission_by_diagnosis.png")

    # -------------------------------------------------------------
    # 4. Monthly Readmission Trend (Temporal)
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(12, 5), facecolor='white')
    df_temp['admission_month'] = pd.to_datetime(df_temp['admission_date']).dt.to_period('M')
    
    monthly = df_temp[df_temp['is_eligible_index_encounter'] == 1].groupby('admission_month')['readmission_flag'].agg(
        rate=lambda s: s.mean() * 100,
        volume='count'
    ).reset_index()
    
    # Filter full years (e.g. 2000 to 2007)
    monthly['month_dt'] = monthly['admission_month'].dt.to_timestamp()
    monthly_sub = monthly[(monthly['month_dt'] >= '2001-01-01') & (monthly['month_dt'] <= '2006-12-31')].copy()
    
    ax.plot(monthly_sub['month_dt'], monthly_sub['rate'], color=NAVY, linewidth=2.2, marker='o', markersize=4, label='Monthly Readmission Rate (%)')
    
    # Rolling 6-month mean
    monthly_sub['rolling_avg'] = monthly_sub['rate'].rolling(window=6, min_periods=1).mean()
    ax.plot(monthly_sub['month_dt'], monthly_sub['rolling_avg'], color=CORAL, linestyle='--', linewidth=2, label='6-Month Moving Average')
    
    ax.set_title("30-Day Hospital Readmission Rate Trend Over Time (2001 - 2006)", fontsize=14, fontweight='bold', pad=15, color=NAVY)
    ax.set_xlabel("Admission Month", fontsize=11, fontweight='bold', color=SLATE)
    ax.set_ylabel("30-Day Readmission Rate (%)", fontsize=11, fontweight='bold', color=SLATE)
    ax.legend(frameon=True, facecolor=LIGHT_BG, edgecolor=NAVY)
    ax.set_ylim(5, 12)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    plt.savefig('figures/04_monthly_trend.png', dpi=300)
    plt.close()
    print("  Generated figures/04_monthly_trend.png")

    # -------------------------------------------------------------
    # 5. Length of Stay vs Readmission Rate
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9, 5), facecolor='white')
    los_stats = eligible_df.groupby('length_of_stay')['readmitted_30_days'].agg(
        rate=lambda s: s.mean() * 100,
        count='count'
    ).reset_index()
    
    # Group lengths >= 11 to 14
    bars = ax.bar(los_stats['length_of_stay'], los_stats['rate'], color=TEAL, width=0.6, edgecolor=NAVY)
    
    ax.set_title("30-Day Readmission Rate by Inpatient Length of Stay (Days)", fontsize=14, fontweight='bold', pad=15, color=NAVY)
    ax.set_xlabel("Length of Stay (Days)", fontsize=11, fontweight='bold', color=SLATE)
    ax.set_ylabel("Readmission Rate (%)", fontsize=11, fontweight='bold', color=SLATE)
    ax.set_xticks(range(1, 15))
    ax.set_ylim(0, 16)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    plt.savefig('figures/05_los_vs_readmission.png', dpi=300)
    plt.close()
    print("  Generated figures/05_los_vs_readmission.png")

    # -------------------------------------------------------------
    # 6. Admission Type Distribution & Readmission Rate
    # -------------------------------------------------------------
    fig, ax1 = plt.subplots(figsize=(9, 5), facecolor='white')
    adm_stats = eligible_df.groupby('admission_type').agg(
        total_encounters=('readmitted_30_days', 'count'),
        readmission_rate=('readmitted_30_days', lambda s: s.mean() * 100)
    ).loc[['Emergency', 'Urgent', 'Elective']].reset_index()
    
    ax2 = ax1.twinx()
    
    # Bar chart on ax1 for volume
    bars = ax1.bar(adm_stats['admission_type'], adm_stats['total_encounters'], color='#CBD5E1', width=0.5, label='Encounter Volume')
    # Line chart on ax2 for rate
    lines = ax2.plot(adm_stats['admission_type'], adm_stats['readmission_rate'], color=CORAL, marker='s', markersize=8, linewidth=2.5, label='Readmission Rate (%)')
    
    for i, row in adm_stats.iterrows():
        ax2.annotate(f"{row['readmission_rate']:.2f}%",
                     xy=(row['admission_type'], row['readmission_rate']),
                     xytext=(0, 8), textcoords="offset points",
                     ha='center', va='bottom', fontsize=11, fontweight='bold', color=CORAL)
                     
    ax1.set_title("Encounter Volume and Readmission Rate by Admission Type", fontsize=14, fontweight='bold', pad=15, color=NAVY)
    ax1.set_xlabel("Admission Type", fontsize=11, fontweight='bold', color=SLATE)
    ax1.set_ylabel("Total Encounters", fontsize=11, fontweight='bold', color=SLATE)
    ax2.set_ylabel("30-Day Readmission Rate (%)", fontsize=11, fontweight='bold', color=CORAL)
    ax2.set_ylim(8, 14)
    ax1.grid(False)
    ax2.grid(False)
    plt.tight_layout()
    plt.savefig('figures/06_admission_type.png', dpi=300)
    plt.close()
    print("  Generated figures/06_admission_type.png")
    
    print("All exploratory figures generated successfully.")


if __name__ == '__main__':
    generate_all_charts()
