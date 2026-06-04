"""
STEP 2: FEATURE ENGINEERING
Create derived features for analysis and machine learning

Features Created:
  • Temporal: Order_Month, Order_Week, Order_Day, Order_Hour, Peak_Hour_Flag
  • Geographic: Distance_km, Distance_Category
  • Rider: Rider_Rating_Category, Rider_Age_Group
  • Delivery: Delivery_Speed, Delivery_Efficiency_Score, Delivery_Status_Code
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

DATA_PATH = Path(__file__).parent / "outputs" / "cleaned_data.csv"
OUTPUT_PATH = Path(__file__).parent / "outputs"

print("=" * 80)
print("LOADING DATA FOR FEATURE ENGINEERING")
print("=" * 80)

df = pd.read_csv(DATA_PATH)
print(f"✓ Data loaded: {df.shape[0]:,} rows × {df.shape[1]} columns")

# ============================================================================
# TEMPORAL FEATURES
# ============================================================================

print("\n" + "=" * 80)
print("CREATING TEMPORAL FEATURES")
print("=" * 80)

# Convert Order_Date to datetime
if 'Order_Date' in df.columns:
    df['Order_Date'] = pd.to_datetime(df['Order_Date'], errors='coerce')
    
    # Extract temporal components
    df['Order_Month'] = df['Order_Date'].dt.month
    df['Order_Month_Name'] = df['Order_Date'].dt.strftime('%B')
    df['Order_Week'] = df['Order_Date'].dt.isocalendar().week
    df['Order_Day'] = df['Order_Date'].dt.day
    df['Order_DayOfWeek'] = df['Order_Date'].dt.day_name()
    df['Order_DayOfWeek_Num'] = df['Order_Date'].dt.dayofweek  # 0=Monday, 6=Sunday
    df['Order_Hour'] = df['Order_Date'].dt.hour
    df['Order_Quarter'] = df['Order_Date'].dt.quarter
    df['Order_Year'] = df['Order_Date'].dt.year
    
    # Peak hour flag (typical peak hours: 12-2pm, 6-9pm)
    df['Peak_Hour_Flag'] = df['Order_Hour'].isin([12, 13, 14, 18, 19, 20, 21]).astype(int)
    
    # Business day vs weekend
    df['Is_Weekend'] = (df['Order_DayOfWeek_Num'] >= 5).astype(int)
    
    print("✓ Temporal features created:")
    print(f"  • Order_Month, Order_Week, Order_Day")
    print(f"  • Order_Hour, Order_DayOfWeek")
    print(f"  • Peak_Hour_Flag, Is_Weekend")
    print(f"  • Order_Quarter, Order_Year")

# ============================================================================
# GEOGRAPHIC FEATURES & DISTANCE CALCULATION
# ============================================================================

print("\n" + "=" * 80)
print("CREATING GEOGRAPHIC FEATURES")
print("=" * 80)

# Calculate Haversine distance
def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points on Earth in kilometers"""
    R = 6371  # Earth radius in km
    
    lat1_rad = np.radians(lat1)
    lon1_rad = np.radians(lon1)
    lat2_rad = np.radians(lat2)
    lon2_rad = np.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = np.sin(dlat/2)**2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(a))
    
    return R * c

# Get latitude/longitude column names
lat_rest = [col for col in df.columns if 'rest' in col.lower() and 'lat' in col.lower()]
lon_rest = [col for col in df.columns if 'rest' in col.lower() and 'lon' in col.lower()]
lat_deliv = [col for col in df.columns if 'deliv' in col.lower() and 'lat' in col.lower()]
lon_deliv = [col for col in df.columns if 'deliv' in col.lower() and 'lon' in col.lower()]

if lat_rest and lon_rest and lat_deliv and lon_deliv:
    lat_rest_col = lat_rest[0]
    lon_rest_col = lon_rest[0]
    lat_deliv_col = lat_deliv[0]
    lon_deliv_col = lon_deliv[0]
    
    # Calculate distance
    df['Distance_km'] = haversine_distance(
        df[lat_rest_col], df[lon_rest_col],
        df[lat_deliv_col], df[lon_deliv_col]
    )
    
    print(f"✓ Distance calculated (Haversine formula)")
    print(f"  • Mean Distance: {df['Distance_km'].mean():.2f} km")
    print(f"  • Max Distance: {df['Distance_km'].max():.2f} km")
    print(f"  • Min Distance: {df['Distance_km'].min():.2f} km")
    
    # Distance categories
    df['Distance_Category'] = pd.cut(df['Distance_km'], 
                                     bins=[0, 5, 10, 20, float('inf')],
                                     labels=['Very_Short', 'Short', 'Medium', 'Long'])
    
    # Store coordinates for mapping
    df['Restaurant_Coordinates'] = list(zip(df[lat_rest_col], df[lon_rest_col]))
    df['Delivery_Coordinates'] = list(zip(df[lat_deliv_col], df[lon_deliv_col]))
    
    print("✓ Distance categories created:")
    print(df['Distance_Category'].value_counts().to_string())

# ============================================================================
# RIDER FEATURES
# ============================================================================

print("\n" + "=" * 80)
print("CREATING RIDER FEATURES")
print("=" * 80)

if 'Delivery_person_Age' in df.columns:
    # Rider age groups
    df['Rider_Age_Group'] = pd.cut(df['Delivery_person_Age'],
                                    bins=[0, 25, 35, 45, 55, 100],
                                    labels=['18-25', '26-35', '36-45', '46-55', '56+'])
    print("✓ Rider age groups created")
    print(df['Rider_Age_Group'].value_counts().sort_index().to_string())

if 'Delivery_person_Ratings' in df.columns:
    # Rider rating categories
    df['Rider_Rating_Category'] = pd.cut(df['Delivery_person_Ratings'],
                                         bins=[0, 2.5, 3.5, 4.2, 5.0],
                                         labels=['Poor', 'Average', 'Good', 'Excellent'])
    print("\n✓ Rider rating categories created")
    print(df['Rider_Rating_Category'].value_counts().to_string())

# ============================================================================
# DELIVERY PERFORMANCE FEATURES
# ============================================================================

print("\n" + "=" * 80)
print("CREATING DELIVERY PERFORMANCE FEATURES")
print("=" * 80)

if 'delivery_time_mins' in df.columns:
    # Delivery speed (km per hour)
    if 'Distance_km' in df.columns:
        df['Delivery_Speed_kmh'] = (df['Distance_km'] / df['delivery_time_mins'] * 60).round(2)
        df['Delivery_Speed_kmh'] = df['Delivery_Speed_kmh'].replace([np.inf, -np.inf], 0)
        
        print(f"✓ Delivery Speed calculated")
        print(f"  • Mean Speed: {df['Delivery_Speed_kmh'].mean():.2f} km/h")
        print(f"  • Median Speed: {df['Delivery_Speed_kmh'].median():.2f} km/h")
    
    # Delivery time categories
    df['Delivery_Speed_Category'] = pd.cut(df['delivery_time_mins'],
                                           bins=[0, 15, 30, 45, 60, float('inf')],
                                           labels=['Very_Fast', 'Fast', 'Normal', 'Slow', 'Very_Slow'])
    
    print("\n✓ Delivery time categories created")
    print(df['Delivery_Speed_Category'].value_counts().to_string())

# ============================================================================
# DELIVERY EFFICIENCY SCORE
# ============================================================================

print("\n" + "=" * 80)
print("CREATING DELIVERY EFFICIENCY SCORE")
print("=" * 80)

# Efficiency Score (0-100): Combination of time, distance, and rating
if all(col in df.columns for col in ['delivery_time_mins', 'Distance_km', 'Delivery_person_Ratings']):
    
    # Normalize metrics (0-1 scale)
    time_normalized = 1 - (df['delivery_time_mins'] - df['delivery_time_mins'].min()) / (df['delivery_time_mins'].max() - df['delivery_time_mins'].min())
    speed_normalized = (df['Delivery_Speed_kmh'] - df['Delivery_Speed_kmh'].min()) / (df['Delivery_Speed_kmh'].max() - df['Delivery_Speed_kmh'].min())
    rating_normalized = df['Delivery_person_Ratings'] / 5.0
    
    # Calculate efficiency score (weighted average)
    df['Delivery_Efficiency_Score'] = (
        time_normalized * 0.3 +  # 30% based on time efficiency
        speed_normalized * 0.3 +  # 30% based on speed
        rating_normalized * 0.4  # 40% based on rating
    ) * 100
    
    df['Delivery_Efficiency_Score'] = df['Delivery_Efficiency_Score'].round(2)
    
    # Efficiency tiers
    df['Efficiency_Tier'] = pd.cut(df['Delivery_Efficiency_Score'],
                                    bins=[0, 30, 50, 70, 100],
                                    labels=['Low', 'Medium', 'High', 'Very_High'])
    
    print("✓ Delivery Efficiency Score created (0-100 scale)")
    print(f"  • Mean Score: {df['Delivery_Efficiency_Score'].mean():.2f}")
    print(f"  • Median Score: {df['Delivery_Efficiency_Score'].median():.2f}")
    print("\nEfficiency Tiers:")
    print(df['Efficiency_Tier'].value_counts().sort_index().to_string())

# ============================================================================
# DELIVERY STATUS & LATE DELIVERY FEATURES
# ============================================================================

print("\n" + "=" * 80)
print("CREATING DELIVERY STATUS FEATURES")
print("=" * 80)

if 'is_late' in df.columns:
    # Delivery status
    df['Delivery_Status'] = df['is_late'].map({1: 'Late', 0: 'On_Time'})
    
    # Late delivery rate by various dimensions
    late_rate = df['is_late'].sum() / len(df) * 100
    on_time_rate = (1 - df['is_late'].sum() / len(df)) * 100
    
    print(f"✓ Delivery Status identified")
    print(f"  • On-Time Deliveries: {on_time_rate:.2f}%")
    print(f"  • Late Deliveries: {late_rate:.2f}%")

# ============================================================================
# MULTIPLE DELIVERIES FEATURE
# ============================================================================

print("\n" + "=" * 80)
print("CREATING EFFICIENCY MULTIPLIER FEATURES")
print("=" * 80)

if 'multiple_deliveries' in df.columns:
    df['Multiple_Deliveries_Flag'] = (df['multiple_deliveries'] > 0).astype(int)
    df['Delivery_Batch_Size'] = df['multiple_deliveries'] + 1  # +1 for current order
    
    print("✓ Multiple deliveries features created")
    print(df['multiple_deliveries'].value_counts().sort_index().head(10).to_string())

# ============================================================================
# TIME-BASED AGGREGATION FEATURES
# ============================================================================

print("\n" + "=" * 80)
print("CREATING TIME-BASED AGGREGATION FEATURES")
print("=" * 80)

# Rider experience/productivity features
if 'Delivery_person_ID' in df.columns:
    # Orders per rider
    rider_order_count = df.groupby('Delivery_person_ID').size().reset_index(name='Rider_Total_Orders')
    df = df.merge(rider_order_count, on='Delivery_person_ID', how='left')
    
    # Average time per rider
    rider_avg_time = df.groupby('Delivery_person_ID')['delivery_time_mins'].mean().reset_index(name='Rider_Avg_Time')
    df = df.merge(rider_avg_time, on='Delivery_person_ID', how='left')
    
    # Late delivery rate per rider
    rider_late_rate = df.groupby('Delivery_person_ID')['is_late'].apply(lambda x: (x.sum() / len(x) * 100)).reset_index(name='Rider_Late_Rate_%')
    df = df.merge(rider_late_rate, on='Delivery_person_ID', how='left')
    
    print("✓ Rider aggregation features created")

# ============================================================================
# RISK SCORE FEATURE
# ============================================================================

print("\n" + "=" * 80)
print("CREATING DELIVERY RISK SCORE")
print("=" * 80)

# Risk score: probability/likelihood of late delivery
# Based on: distance, time_taken, traffic (road type), peak hour, rider rating

risk_factors = []

if 'Distance_km' in df.columns:
    dist_risk = (df['Distance_km'] - df['Distance_km'].min()) / (df['Distance_km'].max() - df['Distance_km'].min())
    risk_factors.append(dist_risk * 0.2)  # 20% weight

if 'Peak_Hour_Flag' in df.columns:
    risk_factors.append(df['Peak_Hour_Flag'] * 0.2)  # 20% weight

if 'Delivery_person_Ratings' in df.columns:
    rating_risk = 1 - (df['Delivery_person_Ratings'] / 5.0)
    risk_factors.append(rating_risk * 0.2)  # 20% weight

if 'Type_of_road' in df.columns:
    road_risk = df['Type_of_road'].map({'Urban': 0.3, 'Metropolitan': 0.2, 'Highway': 0.5}).fillna(0.3)
    risk_factors.append(road_risk * 0.2)  # 20% weight

if 'is_late' in df.columns:
    historical_risk = df['is_late'].astype(float)
    risk_factors.append(historical_risk * 0.2)  # 20% weight

if risk_factors:
    df['Late_Delivery_Risk_Score'] = sum(risk_factors)
    df['Late_Delivery_Risk_Score'] = (df['Late_Delivery_Risk_Score'] * 100).round(2)
    df['Risk_Level'] = pd.cut(df['Late_Delivery_Risk_Score'],
                               bins=[0, 25, 50, 75, 100],
                               labels=['Low', 'Medium', 'High', 'Critical'])
    
    print("✓ Late Delivery Risk Score created (0-100 scale)")
    print(f"  • Mean Risk: {df['Late_Delivery_Risk_Score'].mean():.2f}")
    print(f"  • Risk Level Distribution:")
    print(df['Risk_Level'].value_counts().sort_index().to_string())

# ============================================================================
# SAVE ENGINEERED FEATURES
# ============================================================================

print("\n" + "=" * 80)
print("SAVING ENGINEERED FEATURES")
print("=" * 80)

df.to_csv(OUTPUT_PATH / "featured_data.csv", index=False)
df.to_pickle(OUTPUT_PATH / "featured_data.pkl")

print(f"✓ Featured data saved")
print(f"  • Total rows: {len(df):,}")
print(f"  • Total features: {df.shape[1]}")
print(f"  • New features created: {df.shape[1] - 34}")  # Approximate base columns

# ============================================================================
# FEATURE SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("FEATURE ENGINEERING SUMMARY")
print("=" * 80)

print(f"""
New Features Created:

TEMPORAL FEATURES (7):
  • Order_Month, Order_Week, Order_Day, Order_Hour
  • Order_DayOfWeek, Order_Quarter, Order_Year
  • Peak_Hour_Flag, Is_Weekend

GEOGRAPHIC FEATURES (3):
  • Distance_km (calculated via Haversine)
  • Distance_Category
  • Restaurant/Delivery Coordinates

RIDER FEATURES (2):
  • Rider_Age_Group
  • Rider_Rating_Category

DELIVERY PERFORMANCE FEATURES (4):
  • Delivery_Speed_kmh
  • Delivery_Speed_Category
  • Delivery_Efficiency_Score (0-100)
  • Efficiency_Tier

EFFICIENCY FEATURES (3):
  • Multiple_Deliveries_Flag
  • Delivery_Batch_Size
  • Rider aggregation features (Total Orders, Avg Time, Late Rate)

RISK FEATURES (2):
  • Late_Delivery_Risk_Score (0-100)
  • Risk_Level

STATUS: ✓ FEATURE ENGINEERING COMPLETE
""")

print(f"\nDataset shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"All features ready for analysis and machine learning!")
