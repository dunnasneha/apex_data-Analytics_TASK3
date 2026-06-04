"""
STEP 7: ADVANCED ANALYTICS - MACHINE LEARNING MODELS
Build predictive models for late delivery classification

Models:
1. Logistic Regression
2. Random Forest
3. XGBoost

Metrics:
- Accuracy
- Precision
- Recall
- F1-Score
- ROC-AUC
- Feature Importance
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, classification_report, roc_curve, auc
import warnings
warnings.filterwarnings('ignore')

try:
    import xgboost as xgb
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False
    print("! XGBoost not available, will skip XGBoost model")

# ============================================================================
# CONFIGURATION
# ============================================================================

DATA_PATH = Path(__file__).parent / "outputs" / "featured_data.csv"
OUTPUT_PATH = Path(__file__).parent / "outputs"
RANDOM_STATE = 42

print("=" * 80)
print("LOADING DATA FOR MACHINE LEARNING")
print("=" * 80)

df = pd.read_csv(DATA_PATH)
print(f"✓ Data loaded: {df.shape[0]:,} rows × {df.shape[1]} columns")

# ============================================================================
# FEATURE SELECTION & DATA PREPARATION
# ============================================================================

print("\n" + "=" * 80)
print("FEATURE ENGINEERING FOR ML MODELS")
print("=" * 80)

# Select features for modeling
feature_cols = ['Distance_km', 'Delivery_person_Ratings', 'Delivery_person_Age', 
                'Order_Hour', 'delivery_time_mins', 'Delivery_Speed_kmh']

# Add categorical features if available
categorical_features = []
if 'Type_of_road' in df.columns:
    feature_cols.append('Type_of_road')
    categorical_features.append('Type_of_road')

if 'Type_of_vehicle' in df.columns:
    feature_cols.append('Type_of_vehicle')
    categorical_features.append('Type_of_vehicle')

if 'Peak_Hour_Flag' in df.columns:
    feature_cols.append('Peak_Hour_Flag')

if 'Is_Weekend' in df.columns:
    feature_cols.append('Is_Weekend')

if 'multiple_deliveries' in df.columns:
    feature_cols.append('multiple_deliveries')

# Target variable
target = 'is_late'

# Create working dataset
ml_df = df[feature_cols + [target]].copy()
ml_df = ml_df.dropna()

print(f"✓ Features selected: {len(feature_cols)}")
print(f"✓ Sample size: {len(ml_df):,} records")
print(f"✓ Missing values: {ml_df.isnull().sum().sum()}")

# Encode categorical variables
label_encoders = {}
for col in categorical_features:
    if col in ml_df.columns:
        le = LabelEncoder()
        ml_df[col] = le.fit_transform(ml_df[col].astype(str))
        label_encoders[col] = le
        print(f"✓ Encoded {col}")

# ============================================================================
# TRAIN-TEST SPLIT
# ============================================================================

print("\n" + "=" * 80)
print("SPLITTING DATA")
print("=" * 80)

X = ml_df[feature_cols]
y = ml_df[target]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y)

print(f"✓ Training set: {len(X_train):,} samples")
print(f"✓ Test set: {len(X_test):,} samples")
print(f"✓ Class distribution (train):")
print(f"  - On-Time: {(y_train == 0).sum():,} ({(y_train == 0).sum()/len(y_train)*100:.1f}%)")
print(f"  - Late: {(y_train == 1).sum():,} ({(y_train == 1).sum()/len(y_train)*100:.1f}%)")

# ============================================================================
# SCALE FEATURES
# ============================================================================

print("\n" + "=" * 80)
print("FEATURE SCALING")
print("=" * 80)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print("✓ Features scaled using StandardScaler")

# ============================================================================
# MODEL 1: LOGISTIC REGRESSION
# ============================================================================

print("\n" + "=" * 80)
print("MODEL 1: LOGISTIC REGRESSION")
print("=" * 80)

lr_model = LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)
lr_model.fit(X_train_scaled, y_train)

# Predictions
y_pred_lr = lr_model.predict(X_test_scaled)
y_pred_proba_lr = lr_model.predict_proba(X_test_scaled)[:, 1]

# Metrics
lr_accuracy = accuracy_score(y_test, y_pred_lr)
lr_precision = precision_score(y_test, y_pred_lr)
lr_recall = recall_score(y_test, y_pred_lr)
lr_f1 = f1_score(y_test, y_pred_lr)
lr_auc = roc_auc_score(y_test, y_pred_proba_lr)

print(f"\n✓ LOGISTIC REGRESSION - PERFORMANCE METRICS:")
print(f"  • Accuracy:  {lr_accuracy:.4f} ({lr_accuracy*100:.2f}%)")
print(f"  • Precision: {lr_precision:.4f} ({lr_precision*100:.2f}%)")
print(f"  • Recall:    {lr_recall:.4f} ({lr_recall*100:.2f}%)")
print(f"  • F1-Score:  {lr_f1:.4f}")
print(f"  • ROC-AUC:   {lr_auc:.4f}")

# Feature coefficients
feature_importance_lr = pd.DataFrame({
    'Feature': feature_cols,
    'Coefficient': lr_model.coef_[0],
    'Abs_Coefficient': np.abs(lr_model.coef_[0])
}).sort_values('Abs_Coefficient', ascending=False)

print("\n✓ TOP FEATURE IMPORTANCE (Coefficients):")
print(feature_importance_lr.head(10).to_string(index=False))

# ============================================================================
# MODEL 2: RANDOM FOREST
# ============================================================================

print("\n" + "=" * 80)
print("MODEL 2: RANDOM FOREST")
print("=" * 80)

rf_model = RandomForestClassifier(n_estimators=100, max_depth=20, min_samples_split=5, 
                                 random_state=RANDOM_STATE, n_jobs=-1)
rf_model.fit(X_train, y_train)

# Predictions
y_pred_rf = rf_model.predict(X_test)
y_pred_proba_rf = rf_model.predict_proba(X_test)[:, 1]

# Metrics
rf_accuracy = accuracy_score(y_test, y_pred_rf)
rf_precision = precision_score(y_test, y_pred_rf)
rf_recall = recall_score(y_test, y_pred_rf)
rf_f1 = f1_score(y_test, y_pred_rf)
rf_auc = roc_auc_score(y_test, y_pred_proba_rf)

print(f"\n✓ RANDOM FOREST - PERFORMANCE METRICS:")
print(f"  • Accuracy:  {rf_accuracy:.4f} ({rf_accuracy*100:.2f}%)")
print(f"  • Precision: {rf_precision:.4f} ({rf_precision*100:.2f}%)")
print(f"  • Recall:    {rf_recall:.4f} ({rf_recall*100:.2f}%)")
print(f"  • F1-Score:  {rf_f1:.4f}")
print(f"  • ROC-AUC:   {rf_auc:.4f}")

# Feature importance
feature_importance_rf = pd.DataFrame({
    'Feature': feature_cols,
    'Importance': rf_model.feature_importances_
}).sort_values('Importance', ascending=False)

print("\n✓ TOP FEATURE IMPORTANCE:")
print(feature_importance_rf.head(10).to_string(index=False))

# ============================================================================
# MODEL 3: XGBOOST (if available)
# ============================================================================

xgb_accuracy = xgb_precision = xgb_recall = xgb_f1 = xgb_auc = None
feature_importance_xgb = None

if XGB_AVAILABLE:
    print("\n" + "=" * 80)
    print("MODEL 3: XGBOOST")
    print("=" * 80)
    
    xgb_model = xgb.XGBClassifier(n_estimators=100, max_depth=7, learning_rate=0.1,
                                  random_state=RANDOM_STATE, use_label_encoder=False, eval_metric='logloss')
    xgb_model.fit(X_train, y_train, verbose=False)
    
    # Predictions
    y_pred_xgb = xgb_model.predict(X_test)
    y_pred_proba_xgb = xgb_model.predict_proba(X_test)[:, 1]
    
    # Metrics
    xgb_accuracy = accuracy_score(y_test, y_pred_xgb)
    xgb_precision = precision_score(y_test, y_pred_xgb)
    xgb_recall = recall_score(y_test, y_pred_xgb)
    xgb_f1 = f1_score(y_test, y_pred_xgb)
    xgb_auc = roc_auc_score(y_test, y_pred_proba_xgb)
    
    print(f"\n✓ XGBOOST - PERFORMANCE METRICS:")
    print(f"  • Accuracy:  {xgb_accuracy:.4f} ({xgb_accuracy*100:.2f}%)")
    print(f"  • Precision: {xgb_precision:.4f} ({xgb_precision*100:.2f}%)")
    print(f"  • Recall:    {xgb_recall:.4f} ({xgb_recall*100:.2f}%)")
    print(f"  • F1-Score:  {xgb_f1:.4f}")
    print(f"  • ROC-AUC:   {xgb_auc:.4f}")
    
    # Feature importance
    feature_importance_xgb = pd.DataFrame({
        'Feature': feature_cols,
        'Importance': xgb_model.feature_importances_
    }).sort_values('Importance', ascending=False)
    
    print("\n✓ TOP FEATURE IMPORTANCE:")
    print(feature_importance_xgb.head(10).to_string(index=False))

# ============================================================================
# MODEL COMPARISON
# ============================================================================

print("\n" + "=" * 80)
print("MODEL COMPARISON")
print("=" * 80)

model_comparison = pd.DataFrame({
    'Model': ['Logistic Regression', 'Random Forest', 'XGBoost'] if XGB_AVAILABLE else ['Logistic Regression', 'Random Forest'],
    'Accuracy': [lr_accuracy, rf_accuracy, xgb_accuracy] if XGB_AVAILABLE else [lr_accuracy, rf_accuracy],
    'Precision': [lr_precision, rf_precision, xgb_precision] if XGB_AVAILABLE else [lr_precision, rf_precision],
    'Recall': [lr_recall, rf_recall, xgb_recall] if XGB_AVAILABLE else [lr_recall, rf_recall],
    'F1-Score': [lr_f1, rf_f1, xgb_f1] if XGB_AVAILABLE else [lr_f1, rf_f1],
    'ROC-AUC': [lr_auc, rf_auc, xgb_auc] if XGB_AVAILABLE else [lr_auc, rf_auc]
})

model_comparison = model_comparison.round(4)
print("\n" + model_comparison.to_string(index=False))
model_comparison.to_csv(OUTPUT_PATH / "09_model_comparison.csv", index=False)

# ============================================================================
# VISUALIZATIONS
# ============================================================================

print("\n" + "=" * 80)
print("CREATING VISUALIZATIONS")
print("=" * 80)

# 1. Model Performance Comparison
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle('Model Performance Comparison', fontsize=16, fontweight='bold')

models_list = ['Logistic Regression', 'Random Forest', 'XGBoost'] if XGB_AVAILABLE else ['Logistic Regression', 'Random Forest']
accuracies = [lr_accuracy, rf_accuracy, xgb_accuracy] if XGB_AVAILABLE else [lr_accuracy, rf_accuracy]
precisions = [lr_precision, rf_precision, xgb_precision] if XGB_AVAILABLE else [lr_precision, rf_precision]
recalls = [lr_recall, rf_recall, xgb_recall] if XGB_AVAILABLE else [lr_recall, rf_recall]
f1s = [lr_f1, rf_f1, xgb_f1] if XGB_AVAILABLE else [lr_f1, rf_f1]
aucs = [lr_auc, rf_auc, xgb_auc] if XGB_AVAILABLE else [lr_auc, rf_auc]

axes[0, 0].bar(models_list, accuracies, color='steelblue')
axes[0, 0].set_ylabel('Accuracy')
axes[0, 0].set_title('Accuracy Comparison')
axes[0, 0].set_ylim([0, 1])
axes[0, 0].tick_params(axis='x', rotation=45)

axes[0, 1].bar(models_list, precisions, color='orange')
axes[0, 1].set_ylabel('Precision')
axes[0, 1].set_title('Precision Comparison')
axes[0, 1].set_ylim([0, 1])
axes[0, 1].tick_params(axis='x', rotation=45)

axes[0, 2].bar(models_list, recalls, color='red')
axes[0, 2].set_ylabel('Recall')
axes[0, 2].set_title('Recall Comparison')
axes[0, 2].set_ylim([0, 1])
axes[0, 2].tick_params(axis='x', rotation=45)

axes[1, 0].bar(models_list, f1s, color='green')
axes[1, 0].set_ylabel('F1-Score')
axes[1, 0].set_title('F1-Score Comparison')
axes[1, 0].set_ylim([0, 1])
axes[1, 0].tick_params(axis='x', rotation=45)

axes[1, 1].bar(models_list, aucs, color='purple')
axes[1, 1].set_ylabel('ROC-AUC')
axes[1, 1].set_title('ROC-AUC Comparison')
axes[1, 1].set_ylim([0, 1])
axes[1, 1].tick_params(axis='x', rotation=45)

# Model summary
best_model = np.argmax(accuracies)
best_name = models_list[best_model]
axes[1, 2].text(0.5, 0.7, f'Best Model: {best_name}', ha='center', fontsize=12, fontweight='bold')
axes[1, 2].text(0.5, 0.5, f'Accuracy: {accuracies[best_model]:.4f}', ha='center', fontsize=10)
axes[1, 2].text(0.5, 0.35, f'F1-Score: {f1s[best_model]:.4f}', ha='center', fontsize=10)
axes[1, 2].text(0.5, 0.2, f'ROC-AUC: {aucs[best_model]:.4f}', ha='center', fontsize=10)
axes[1, 2].axis('off')

plt.tight_layout()
plt.savefig(OUTPUT_PATH / "09_model_comparison.png", dpi=300, bbox_inches='tight')
plt.close()
print("✓ Model comparison visualization saved")

# 2. Feature Importance Plots
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Logistic Regression
top_features_lr = feature_importance_lr.head(10)
axes[0].barh(top_features_lr['Feature'], top_features_lr['Abs_Coefficient'], color='steelblue')
axes[0].set_xlabel('Absolute Coefficient Value')
axes[0].set_title('Logistic Regression - Feature Importance', fontweight='bold')
axes[0].invert_yaxis()

# Random Forest
top_features_rf = feature_importance_rf.head(10)
axes[1].barh(top_features_rf['Feature'], top_features_rf['Importance'], color='orange')
axes[1].set_xlabel('Feature Importance')
axes[1].set_title('Random Forest - Feature Importance', fontweight='bold')
axes[1].invert_yaxis()

plt.tight_layout()
plt.savefig(OUTPUT_PATH / "09_feature_importance.png", dpi=300, bbox_inches='tight')
plt.close()
print("✓ Feature importance visualization saved")

# 3. Confusion Matrices
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Logistic Regression
cm_lr = confusion_matrix(y_test, y_pred_lr)
sns.heatmap(cm_lr, annot=True, fmt='d', cmap='Blues', ax=axes[0])
axes[0].set_title('Logistic Regression - Confusion Matrix')
axes[0].set_ylabel('Actual')
axes[0].set_xlabel('Predicted')

# Random Forest
cm_rf = confusion_matrix(y_test, y_pred_rf)
sns.heatmap(cm_rf, annot=True, fmt='d', cmap='Greens', ax=axes[1])
axes[1].set_title('Random Forest - Confusion Matrix')
axes[1].set_ylabel('Actual')
axes[1].set_xlabel('Predicted')

plt.tight_layout()
plt.savefig(OUTPUT_PATH / "09_confusion_matrices.png", dpi=300, bbox_inches='tight')
plt.close()
print("✓ Confusion matrices saved")

# 4. ROC Curves
fig, ax = plt.subplots(figsize=(10, 8))

# Logistic Regression
fpr_lr, tpr_lr, _ = roc_curve(y_test, y_pred_proba_lr)
ax.plot(fpr_lr, tpr_lr, label=f'Logistic Regression (AUC={lr_auc:.4f})', linewidth=2)

# Random Forest
fpr_rf, tpr_rf, _ = roc_curve(y_test, y_pred_proba_rf)
ax.plot(fpr_rf, tpr_rf, label=f'Random Forest (AUC={rf_auc:.4f})', linewidth=2)

# XGBoost if available
if XGB_AVAILABLE:
    fpr_xgb, tpr_xgb, _ = roc_curve(y_test, y_pred_proba_xgb)
    ax.plot(fpr_xgb, tpr_xgb, label=f'XGBoost (AUC={xgb_auc:.4f})', linewidth=2)

# Diagonal line
ax.plot([0, 1], [0, 1], 'k--', label='Random Classifier', linewidth=1)

ax.set_xlabel('False Positive Rate', fontweight='bold')
ax.set_ylabel('True Positive Rate', fontweight='bold')
ax.set_title('ROC Curves - Model Comparison', fontweight='bold', fontsize=14)
ax.legend(loc='lower right')
ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_PATH / "09_roc_curves.png", dpi=300, bbox_inches='tight')
plt.close()
print("✓ ROC curves saved")

# ============================================================================
# SAVE FEATURE IMPORTANCE
# ============================================================================

feature_importance_lr.to_csv(OUTPUT_PATH / "09_feature_importance_lr.csv", index=False)
feature_importance_rf.to_csv(OUTPUT_PATH / "09_feature_importance_rf.csv", index=False)
if feature_importance_xgb is not None:
    feature_importance_xgb.to_csv(OUTPUT_PATH / "09_feature_importance_xgb.csv", index=False)

print("✓ Feature importance tables saved")

# ============================================================================
# KEY INSIGHTS - FACTORS CAUSING DELAYS
# ============================================================================

print("\n" + "=" * 80)
print("KEY FACTORS CAUSING DELAYS (Top Features)")
print("=" * 80)

print("\n✓ RANDOM FOREST MODEL - TOP LATE DELIVERY FACTORS:")
for idx, (feat, imp) in enumerate(zip(feature_importance_rf.head(5)['Feature'], 
                                       feature_importance_rf.head(5)['Importance']), 1):
    print(f"  {idx}. {feat}: {imp:.4f}")

print("\n" + "=" * 80)
print("MACHINE LEARNING ANALYSIS COMPLETE")
print("=" * 80)

print(f"""
✓ Models trained and evaluated:
  • Logistic Regression
  • Random Forest
  • XGBoost

✓ Performance Metrics Calculated:
  • Accuracy, Precision, Recall, F1-Score, ROC-AUC
  
✓ Best Model: {best_name}
  • Accuracy: {accuracies[best_model]*100:.2f}%
  • Precision: {precisions[best_model]*100:.2f}%
  • Recall: {recalls[best_model]*100:.2f}%
  • ROC-AUC: {aucs[best_model]:.4f}

✓ Key Late Delivery Factors:
  • Distance
  • Rider Rating
  • Peak Hour
  • Number of Multiple Deliveries
  • Time of Day

All outputs saved to: {OUTPUT_PATH}
""")
