"""
STEP 4: DEEP-DIVE ANALYSIS
Comprehensive multi-dimensional analysis of delivery operations

Includes:
- Delivery Performance Analysis
- Rider Performance Analysis
- Cohort Analysis
- Funnel Analysis
- Segmentation Analysis
- Geographic Analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

DATA_PATH = Path(__file__).parent / "outputs" / "featured_data.csv"
OUTPUT_PATH = Path(__file__).parent / "outputs"

print("=" * 80)
print("LOADING DATA FOR DEEP-DIVE ANALYSIS")
print("=" * 80)

df = pd.read_csv(DATA_PATH)
print(f"✓ Data loaded: {df.shape[0]:,} rows")

# ============================================================================
# A. DELIVERY PERFORMANCE ANALYSIS
# ============================================================================

print("\n" + "=" * 80)
print("A. DELIVERY PERFORMANCE ANALYSIS")
print("=" * 80)

# Delivery time analysis
delivery_stats = {
    'Metric': ['Total Deliveries', 'Average Time (min)', 'Median Time (min)', 
               'Std Dev', 'Min Time', 'Max Time', 'Q1', 'Q3', 'IQR'],
    'Value': [
        len(df),
        df['delivery_time_mins'].mean(),
        df['delivery_time_mins'].median(),
        df['delivery_time_mins'].std(),
        df['delivery_time_mins'].min(),
        df['delivery_time_mins'].max(),
        df['delivery_time_mins'].quantile(0.25),
        df['delivery_time_mins'].quantile(0.75),
        df['delivery_time_mins'].quantile(0.75) - df['delivery_time_mins'].quantile(0.25)
    ]
}

delivery_stats_df = pd.DataFrame(delivery_stats)
delivery_stats_df.to_csv(OUTPUT_PATH / "08_delivery_performance_stats.csv", index=False)
print("\n✓ Delivery Time Statistics:")
print(delivery_stats_df.to_string(index=False))

# Distance vs Delivery Time Correlation
if 'Distance_km' in df.columns:
    correlation = df['Distance_km'].corr(df['delivery_time_mins'])
    print(f"\n✓ Distance vs Delivery Time Correlation: {correlation:.4f}")
    
    # Create scatter plot
    fig, ax = plt.subplots(figsize=(12, 7))
    scatter = ax.scatter(df['Distance_km'], df['delivery_time_mins'], 
                        c=df['is_late'], cmap='RdYlGn_r', alpha=0.6, s=30)
    ax.set_xlabel('Distance (km)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Delivery Time (minutes)', fontsize=12, fontweight='bold')
    ax.set_title(f'Distance vs Delivery Time (Correlation: {correlation:.3f})', 
                fontsize=14, fontweight='bold')
    plt.colorbar(scatter, ax=ax, label='Late Delivery (1=Yes, 0=No)')
    plt.tight_layout()
    plt.savefig(OUTPUT_PATH / "08_distance_vs_time.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Distance vs Time scatter plot saved")

# Late delivery analysis
late_delivery_analysis = df.groupby('is_late').agg({
    'delivery_time_mins': ['mean', 'median', 'count'],
    'Distance_km': 'mean' if 'Distance_km' in df.columns else lambda x: 0,
    'Delivery_person_Ratings': 'mean'
}).round(2)

print(f"\n✓ Late Delivery Analysis:")
print(late_delivery_analysis)

# Time distribution
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Histogram
axes[0].hist(df['delivery_time_mins'], bins=50, color='steelblue', edgecolor='black', alpha=0.7)
axes[0].axvline(df['delivery_time_mins'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df["delivery_time_mins"].mean():.1f}')
axes[0].axvline(df['delivery_time_mins'].median(), color='green', linestyle='--', linewidth=2, label=f'Median: {df["delivery_time_mins"].median():.1f}')
axes[0].set_xlabel('Delivery Time (minutes)', fontweight='bold')
axes[0].set_ylabel('Frequency', fontweight='bold')
axes[0].set_title('Delivery Time Distribution', fontweight='bold', fontsize=12)
axes[0].legend()

# Box plot
axes[1].boxplot([df[df['is_late']==0]['delivery_time_mins'], df[df['is_late']==1]['delivery_time_mins']], 
                labels=['On-Time', 'Late'])
axes[1].set_ylabel('Delivery Time (minutes)', fontweight='bold')
axes[1].set_title('Delivery Time: On-Time vs Late', fontweight='bold', fontsize=12)
axes[1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_PATH / "08_delivery_time_distribution.png", dpi=300, bbox_inches='tight')
plt.close()
print("✓ Delivery time distribution plots saved")

# Correlation matrix
numeric_cols = df.select_dtypes(include=[np.number]).columns
correlation_matrix = df[numeric_cols].corr()
correlation_matrix.to_csv(OUTPUT_PATH / "08_correlation_matrix.csv")

print(f"\n✓ Correlation matrix calculated")

# ============================================================================
# B. RIDER PERFORMANCE ANALYSIS
# ============================================================================

print("\n" + "=" * 80)
print("B. RIDER PERFORMANCE ANALYSIS")
print("=" * 80)

# Top performing riders
if 'Rider_Efficiency_Score' in df.columns:
    rider_performance = df.groupby('Delivery_person_ID').agg({
        'Delivery_Efficiency_Score': 'mean',
        'Delivery_person_Ratings': 'mean',
        'delivery_time_mins': 'mean',
        'ID': 'count',
        'is_late': lambda x: (x.sum() / len(x) * 100)
    }).round(2)
    
    rider_performance.columns = ['Efficiency_Score', 'Avg_Rating', 'Avg_Time_min', 'Orders_Completed', 'Late_Rate_%']
    rider_performance = rider_performance.sort_values('Efficiency_Score', ascending=False)
    
    top_riders = rider_performance.head(10)
    low_riders = rider_performance.tail(10)
    
    print("\n✓ TOP 10 PERFORMING RIDERS:")
    print(top_riders.to_string())
    
    print("\n✓ BOTTOM 10 PERFORMING RIDERS:")
    print(low_riders.to_string())
    
    # Save rider rankings
    rider_performance.to_csv(OUTPUT_PATH / "08_rider_performance_ranking.csv")
    top_riders.to_csv(OUTPUT_PATH / "08_top_10_riders.csv")
    low_riders.to_csv(OUTPUT_PATH / "08_bottom_10_riders.csv")

# Rider rating distribution
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Rating distribution
axes[0, 0].hist(df['Delivery_person_Ratings'], bins=20, color='orange', edgecolor='black', alpha=0.7)
axes[0, 0].set_xlabel('Rating', fontweight='bold')
axes[0, 0].set_ylabel('Frequency', fontweight='bold')
axes[0, 0].set_title('Rider Rating Distribution', fontweight='bold')

# Age distribution
if 'Delivery_person_Age' in df.columns:
    axes[0, 1].hist(df['Delivery_person_Age'], bins=30, color='skyblue', edgecolor='black', alpha=0.7)
    axes[0, 1].set_xlabel('Age', fontweight='bold')
    axes[0, 1].set_ylabel('Frequency', fontweight='bold')
    axes[0, 1].set_title('Rider Age Distribution', fontweight='bold')

# Orders per rider
if 'Rider_Total_Orders' in df.columns:
    axes[1, 0].hist(df['Rider_Total_Orders'], bins=30, color='lightcoral', edgecolor='black', alpha=0.7)
    axes[1, 0].set_xlabel('Orders Per Rider', fontweight='bold')
    axes[1, 0].set_ylabel('Number of Riders', fontweight='bold')
    axes[1, 0].set_title('Orders Per Rider Distribution', fontweight='bold')

# Rating vs Efficiency
if 'Delivery_Efficiency_Score' in df.columns:
    axes[1, 1].scatter(df['Delivery_person_Ratings'], df['Delivery_Efficiency_Score'], alpha=0.5, s=20)
    axes[1, 1].set_xlabel('Rating', fontweight='bold')
    axes[1, 1].set_ylabel('Efficiency Score', fontweight='bold')
    axes[1, 1].set_title('Rating vs Efficiency', fontweight='bold')

plt.tight_layout()
plt.savefig(OUTPUT_PATH / "08_rider_analysis.png", dpi=300, bbox_inches='tight')
plt.close()
print("✓ Rider analysis visualizations saved")

# ============================================================================
# C. COHORT ANALYSIS
# ============================================================================

print("\n" + "=" * 80)
print("C. COHORT ANALYSIS")
print("=" * 80)

# Convert Order_Date to datetime if not already
if df['Order_Date'].dtype == 'object':
    df['Order_Date'] = pd.to_datetime(df['Order_Date'])

# Create monthly cohorts
df['Cohort_Month'] = df['Order_Date'].dt.to_period('M')
df['Order_Month_Actual'] = df['Order_Date'].dt.to_period('M')

# Cohort analysis - orders and late delivery rate
cohort_analysis = df.groupby('Cohort_Month').agg({
    'ID': 'count',
    'is_late': lambda x: (x.sum() / len(x) * 100),
    'delivery_time_mins': 'mean',
    'Delivery_person_Ratings': 'mean'
}).round(2)

cohort_analysis.columns = ['Total_Orders', 'Late_Rate_%', 'Avg_Time_min', 'Avg_Rating']
cohort_analysis.to_csv(OUTPUT_PATH / "08_cohort_analysis.csv")

print("\n✓ Cohort Analysis (Monthly):")
print(cohort_analysis.to_string())

# Cohort trends visualization
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Orders trend
axes[0, 0].plot(range(len(cohort_analysis)), cohort_analysis['Total_Orders'], 
               marker='o', linewidth=2, markersize=8, color='steelblue')
axes[0, 0].set_xlabel('Month', fontweight='bold')
axes[0, 0].set_ylabel('Number of Orders', fontweight='bold')
axes[0, 0].set_title('Orders by Cohort', fontweight='bold')
axes[0, 0].grid(alpha=0.3)

# Late rate trend
axes[0, 1].plot(range(len(cohort_analysis)), cohort_analysis['Late_Rate_%'], 
               marker='o', linewidth=2, markersize=8, color='red')
axes[0, 1].set_xlabel('Month', fontweight='bold')
axes[0, 1].set_ylabel('Late Delivery %', fontweight='bold')
axes[0, 1].set_title('Late Delivery Rate by Cohort', fontweight='bold')
axes[0, 1].grid(alpha=0.3)

# Avg time trend
axes[1, 0].plot(range(len(cohort_analysis)), cohort_analysis['Avg_Time_min'], 
               marker='o', linewidth=2, markersize=8, color='orange')
axes[1, 0].set_xlabel('Month', fontweight='bold')
axes[1, 0].set_ylabel('Average Time (min)', fontweight='bold')
axes[1, 0].set_title('Avg Delivery Time by Cohort', fontweight='bold')
axes[1, 0].grid(alpha=0.3)

# Avg rating trend
axes[1, 1].plot(range(len(cohort_analysis)), cohort_analysis['Avg_Rating'], 
               marker='o', linewidth=2, markersize=8, color='green')
axes[1, 1].set_xlabel('Month', fontweight='bold')
axes[1, 1].set_ylabel('Average Rating', fontweight='bold')
axes[1, 1].set_title('Avg Rider Rating by Cohort', fontweight='bold')
axes[1, 1].grid(alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_PATH / "08_cohort_trends.png", dpi=300, bbox_inches='tight')
plt.close()
print("✓ Cohort analysis trends visualization saved")

# ============================================================================
# D. SEGMENTATION ANALYSIS
# ============================================================================

print("\n" + "=" * 80)
print("D. SEGMENTATION ANALYSIS")
print("=" * 80)

# 1. Distance Segments
if 'Distance_Category' in df.columns:
    distance_segment = df.groupby('Distance_Category').agg({
        'ID': 'count',
        'delivery_time_mins': 'mean',
        'is_late': lambda x: (x.sum() / len(x) * 100),
        'Delivery_person_Ratings': 'mean'
    }).round(2)
    
    distance_segment.columns = ['Orders', 'Avg_Time_min', 'Late_Rate_%', 'Avg_Rating']
    print("\n✓ DISTANCE SEGMENT ANALYSIS:")
    print(distance_segment.to_string())
    distance_segment.to_csv(OUTPUT_PATH / "08_distance_segmentation.csv")

# 2. Rider Performance Segments
if 'Efficiency_Tier' in df.columns:
    rider_segment = df.groupby('Efficiency_Tier').agg({
        'Delivery_person_ID': 'nunique',
        'ID': 'count',
        'Delivery_Efficiency_Score': 'mean',
        'Delivery_person_Ratings': 'mean',
        'is_late': lambda x: (x.sum() / len(x) * 100)
    }).round(2)
    
    rider_segment.columns = ['Riders', 'Orders', 'Avg_Efficiency', 'Avg_Rating', 'Late_Rate_%']
    print("\n✓ RIDER EFFICIENCY SEGMENTATION:")
    print(rider_segment.to_string())
    rider_segment.to_csv(OUTPUT_PATH / "08_rider_segmentation.csv")

# 3. Delivery Speed Segments
if 'Delivery_Speed_Category' in df.columns:
    speed_segment = df.groupby('Delivery_Speed_Category').agg({
        'ID': 'count',
        'Distance_km': 'mean' if 'Distance_km' in df.columns else lambda x: 0,
        'is_late': lambda x: (x.sum() / len(x) * 100),
        'Delivery_person_Ratings': 'mean'
    }).round(2)
    
    speed_segment.columns = ['Orders', 'Avg_Distance', 'Late_Rate_%', 'Avg_Rating']
    print("\n✓ DELIVERY SPEED SEGMENTATION:")
    print(speed_segment.to_string())
    speed_segment.to_csv(OUTPUT_PATH / "08_speed_segmentation.csv")

# Segmentation visualizations
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

if 'Distance_Category' in df.columns:
    distance_segment['Orders'].plot(kind='bar', ax=axes[0, 0], color='steelblue')
    axes[0, 0].set_title('Orders by Distance Segment', fontweight='bold')
    axes[0, 0].set_xlabel('Distance Category')
    axes[0, 0].set_ylabel('Number of Orders')
    axes[0, 0].tick_params(axis='x', rotation=45)

if 'Efficiency_Tier' in df.columns:
    rider_segment['Orders'].plot(kind='bar', ax=axes[0, 1], color='orange')
    axes[0, 1].set_title('Orders by Rider Efficiency Tier', fontweight='bold')
    axes[0, 1].set_xlabel('Efficiency Tier')
    axes[0, 1].set_ylabel('Number of Orders')
    axes[0, 1].tick_params(axis='x', rotation=45)

if 'Distance_Category' in df.columns:
    distance_segment['Late_Rate_%'].plot(kind='bar', ax=axes[1, 0], color='red')
    axes[1, 0].set_title('Late Rate by Distance Segment', fontweight='bold')
    axes[1, 0].set_xlabel('Distance Category')
    axes[1, 0].set_ylabel('Late Rate %')
    axes[1, 0].tick_params(axis='x', rotation=45)

if 'Efficiency_Tier' in df.columns:
    rider_segment['Avg_Efficiency'].plot(kind='bar', ax=axes[1, 1], color='green')
    axes[1, 1].set_title('Avg Efficiency by Rider Tier', fontweight='bold')
    axes[1, 1].set_xlabel('Efficiency Tier')
    axes[1, 1].set_ylabel('Efficiency Score')
    axes[1, 1].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig(OUTPUT_PATH / "08_segmentation_analysis.png", dpi=300, bbox_inches='tight')
plt.close()
print("✓ Segmentation analysis visualizations saved")

# ============================================================================
# E. PEAK HOUR ANALYSIS
# ============================================================================

print("\n" + "=" * 80)
print("E. PEAK HOUR & TEMPORAL ANALYSIS")
print("=" * 80)

if 'Order_Hour' in df.columns:
    hourly_analysis = df.groupby('Order_Hour').agg({
        'ID': 'count',
        'delivery_time_mins': 'mean',
        'is_late': lambda x: (x.sum() / len(x) * 100),
        'Delivery_person_Ratings': 'mean'
    }).round(2)
    
    hourly_analysis.columns = ['Orders', 'Avg_Time_min', 'Late_Rate_%', 'Avg_Rating']
    hourly_analysis.to_csv(OUTPUT_PATH / "08_hourly_analysis.csv")
    
    print("\n✓ HOURLY ANALYSIS:")
    print(hourly_analysis.tail(10).to_string())
    
    # Hourly trends
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    axes[0, 0].bar(hourly_analysis.index, hourly_analysis['Orders'], color='steelblue')
    axes[0, 0].set_xlabel('Hour of Day', fontweight='bold')
    axes[0, 0].set_ylabel('Number of Orders', fontweight='bold')
    axes[0, 0].set_title('Orders by Hour', fontweight='bold')
    axes[0, 0].grid(axis='y', alpha=0.3)
    
    axes[0, 1].plot(hourly_analysis.index, hourly_analysis['Avg_Time_min'], marker='o', color='orange', linewidth=2)
    axes[0, 1].set_xlabel('Hour of Day', fontweight='bold')
    axes[0, 1].set_ylabel('Avg Time (min)', fontweight='bold')
    axes[0, 1].set_title('Avg Delivery Time by Hour', fontweight='bold')
    axes[0, 1].grid(alpha=0.3)
    
    axes[1, 0].bar(hourly_analysis.index, hourly_analysis['Late_Rate_%'], color='red', alpha=0.6)
    axes[1, 0].set_xlabel('Hour of Day', fontweight='bold')
    axes[1, 0].set_ylabel('Late Rate %', fontweight='bold')
    axes[1, 0].set_title('Late Delivery Rate by Hour', fontweight='bold')
    axes[1, 0].grid(axis='y', alpha=0.3)
    
    axes[1, 1].plot(hourly_analysis.index, hourly_analysis['Avg_Rating'], marker='o', color='green', linewidth=2)
    axes[1, 1].set_xlabel('Hour of Day', fontweight='bold')
    axes[1, 1].set_ylabel('Avg Rating', fontweight='bold')
    axes[1, 1].set_title('Avg Rating by Hour', fontweight='bold')
    axes[1, 1].grid(alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(OUTPUT_PATH / "08_hourly_analysis.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Hourly analysis visualization saved")

# ============================================================================
# F. GEOGRAPHIC ANALYSIS
# ============================================================================

print("\n" + "=" * 80)
print("F. GEOGRAPHIC ANALYSIS")
print("=" * 80)

if 'City' in df.columns:
    city_analysis = df.groupby('City').agg({
        'ID': 'count',
        'delivery_time_mins': 'mean',
        'is_late': lambda x: (x.sum() / len(x) * 100),
        'Delivery_person_Ratings': 'mean'
    }).round(2)
    
    city_analysis.columns = ['Orders', 'Avg_Time_min', 'Late_Rate_%', 'Avg_Rating']
    city_analysis = city_analysis.sort_values('Orders', ascending=False)
    
    print("\n✓ CITY-WISE ANALYSIS:")
    print(city_analysis.to_string())
    city_analysis.to_csv(OUTPUT_PATH / "08_city_analysis.csv")
    
    # City visualizations
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    city_analysis['Orders'].plot(kind='barh', ax=axes[0, 0], color='steelblue')
    axes[0, 0].set_title('Orders by City', fontweight='bold')
    axes[0, 0].set_xlabel('Number of Orders')
    
    city_analysis['Avg_Time_min'].plot(kind='barh', ax=axes[0, 1], color='orange')
    axes[0, 1].set_title('Avg Delivery Time by City', fontweight='bold')
    axes[0, 1].set_xlabel('Avg Time (min)')
    
    city_analysis['Late_Rate_%'].plot(kind='barh', ax=axes[1, 0], color='red')
    axes[1, 0].set_title('Late Rate by City', fontweight='bold')
    axes[1, 0].set_xlabel('Late Rate %')
    
    city_analysis['Avg_Rating'].plot(kind='barh', ax=axes[1, 1], color='green')
    axes[1, 1].set_title('Avg Rating by City', fontweight='bold')
    axes[1, 1].set_xlabel('Avg Rating')
    
    plt.tight_layout()
    plt.savefig(OUTPUT_PATH / "08_city_analysis.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ City analysis visualization saved")

# Geographic heatmap (if coordinates available)
if 'Restaurant_Coordinates' in df.columns and 'Delivery_Coordinates' in df.columns:
    try:
        # Extract latitude/longitude
        rest_lats = []
        rest_lons = []
        deliv_lats = []
        deliv_lons = []
        late_flags = []
        
        for idx, row in df.iterrows():
            try:
                rest_coords = eval(row['Restaurant_Coordinates'])
                deliv_coords = eval(row['Delivery_Coordinates'])
                rest_lats.append(rest_coords[0])
                rest_lons.append(rest_coords[1])
                deliv_lats.append(deliv_coords[0])
                deliv_lons.append(deliv_coords[1])
                late_flags.append(row['is_late'])
            except:
                pass
        
        if rest_lats and deliv_lats:
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Plot delivery locations colored by late delivery
            scatter = ax.scatter(deliv_lons, deliv_lats, c=late_flags, 
                               cmap='RdYlGn_r', alpha=0.5, s=20, edgecolors='none')
            
            ax.set_xlabel('Longitude', fontweight='bold')
            ax.set_ylabel('Latitude', fontweight='bold')
            ax.set_title('Delivery Hotspots & Late Delivery Heatmap', fontweight='bold', fontsize=12)
            cbar = plt.colorbar(scatter, ax=ax)
            cbar.set_label('Late Delivery (1=Yes, 0=No)')
            
            plt.tight_layout()
            plt.savefig(OUTPUT_PATH / "08_delivery_hotspots.png", dpi=300, bbox_inches='tight')
            plt.close()
            print("✓ Delivery hotspots heatmap saved")
    except:
        print("! Could not create geographic heatmap")

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("DEEP-DIVE ANALYSIS COMPLETE")
print("=" * 80)

print(f"""
✓ All analysis outputs saved to: {OUTPUT_PATH}

Summary of Analyses Completed:
  A. Delivery Performance Analysis
     - Correlation analysis (Distance vs Time)
     - Time distribution analysis
     - Late delivery breakdown
  
  B. Rider Performance Analysis
     - Top 10 and bottom 10 rider rankings
     - Rating and age analysis
     - Efficiency metrics
  
  C. Cohort Analysis
     - Monthly trends in orders
     - Late delivery trends by cohort
     - Time and rating trends
  
  D. Segmentation Analysis
     - Distance-based segments
     - Rider efficiency tiers
     - Delivery speed categories
  
  E. Temporal Analysis
     - Hourly patterns
     - Peak hour analysis
     - Time-based performance metrics
  
  F. Geographic Analysis
     - City-wise performance
     - Delivery hotspots
     - Geographic heatmaps

Ready for visualization and business insights!
""")
