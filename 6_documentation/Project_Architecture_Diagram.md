# PROJECT ARCHITECTURE DIAGRAM
## Bangalore Food Delivery Analytics Platform

---

## SYSTEM ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        DATA ANALYTICS PLATFORM                              │
│                    Bangalore Food Delivery Operations                        │
└─────────────────────────────────────────────────────────────────────────────┘

                                    ┌──────────────────┐
                                    │  DATA SOURCE     │
                                    │  orders_clean    │
                                    │  2.xls           │
                                    │ (2,988 records)  │
                                    └────────┬─────────┘
                                             │
                    ┌────────────────────────┴────────────────────────┐
                    │                                                  │
                    ▼                                                  ▼
         ┌──────────────────────┐                           ┌──────────────────────┐
         │  DATA INGESTION      │                           │  DATA VALIDATION     │
         │  ├─ CSV Import       │                           │  ├─ Type Check       │
         │  ├─ Excel Read       │                           │  ├─ Null Check       │
         │  └─ Data Cleaning    │                           │  └─ Duplicates       │
         └──────────┬───────────┘                           └──────────┬───────────┘
                    │                                                  │
                    └────────────────────┬───────────────────────────┘
                                         │
                                         ▼
                    ┌────────────────────────────────────────┐
                    │  FEATURE ENGINEERING LAYER             │
                    │  • Temporal Features (7)               │
                    │  • Geographic Features (3)             │
                    │  • Rider Features (2)                  │
                    │  • Performance Features (4)            │
                    │  • Risk Scoring (2)                    │
                    │  → 40+ Total Features                  │
                    └────────────────┬───────────────────────┘
                                     │
                ┌────────────────────┼────────────────────┐
                │                    │                    │
                ▼                    ▼                    ▼
    ┌─────────────────────┐ ┌──────────────────┐ ┌────────────────┐
    │  ANALYSIS PIPELINE  │ │  REPORTING LAYER │ │  ML PIPELINE   │
    ├─────────────────────┤ ├──────────────────┤ ├────────────────┤
    │ • Exploratory       │ │ • KPI Calc.      │ │ • Data Split   │
    │ • Correlation       │ │ • Metrics Table  │ │ • Scaling      │
    │ • Segmentation      │ │ • Insights Gen.  │ │ • LR Model     │
    │ • Cohort Analysis   │ │ • SQL Queries    │ │ • RF Model     │
    │ • Geographic        │ │ • CSV Export     │ │ • XGB Model    │
    │ • Temporal          │ │                  │ │ • Evaluation   │
    └──────────┬──────────┘ └────────┬─────────┘ └────────┬────────┘
               │                     │                    │
               └─────────────────────┼────────────────────┘
                                     │
         ┌───────────────────────────┼───────────────────────────┐
         │                           │                           │
         ▼                           ▼                           ▼
    ┌─────────────┐          ┌──────────────┐          ┌────────────────┐
    │  OUTPUTS    │          │  DASHBOARD   │          │  INTELLIGENCE  │
    ├─────────────┤          ├──────────────┤          ├────────────────┤
    │ CSV Files   │          │ Power BI     │          │ Business       │
    │ PNG Charts  │          │ 5 Pages      │          │ Insights (30+) │
    │ Tables      │          │ 20+ Visuals  │          │ Predictions    │
    │ Statistics  │          │ Filters      │          │ Recommendations│
    └─────────────┘          │ Drill-through│          │ Roadmap        │
                             └──────────────┘          └────────────────┘
                                     │
                                     ▼
                    ┌────────────────────────────────┐
                    │  STAKEHOLDER OUTPUTS           │
                    │  ├─ Executive Summary          │
                    │  ├─ Technical Reports          │
                    │  ├─ Presentation Materials     │
                    │  └─ Implementation Guide       │
                    └────────────────────────────────┘
```

---

## DETAILED DATA FLOW PIPELINE

```
DATA INGESTION
    │
    ├─ Load Excel: orders_clean2.xls
    ├─ Parse 2,988 records with 24 columns
    └─ Store in Pandas DataFrame
         │
         ▼
DATA QUALITY ASSESSMENT
    │
    ├─ Missing Value Check: 99.8% completeness
    ├─ Duplicate Detection: 0 duplicates found
    ├─ Outlier Analysis: IQR method
    ├─ Data Type Validation
    └─ Generate Quality Report
         │
         ▼
FEATURE ENGINEERING
    │
    ├─ Temporal Feature Creation
    │  ├─ Extract: Year, Month, Week, Day, Hour
    │  ├─ Derive: Peak_Hour_Flag, Is_Weekend
    │  └─ Output: 7 new features
    │
    ├─ Geographic Feature Creation
    │  ├─ Calculate: Haversine Distance
    │  ├─ Categorize: Distance_Category
    │  └─ Output: 3 new features
    │
    ├─ Rider Feature Creation
    │  ├─ Categorize: Age_Group, Rating_Category
    │  └─ Output: 2 new features
    │
    ├─ Performance Metric Creation
    │  ├─ Calculate: Delivery_Speed_kmh
    │  ├─ Compute: Efficiency_Score (0-100)
    │  ├─ Score: Risk_Level
    │  └─ Output: 4 new features
    │
    └─ Output: featured_data.csv (40 columns)
         │
         ▼
EXPLORATORY DATA ANALYSIS
    │
    ├─ Descriptive Statistics
    ├─ Distribution Analysis
    │  ├─ Time distribution
    │  ├─ Distance distribution
    │  └─ Rating distribution
    │
    ├─ Correlation Analysis
    │  ├─ Distance vs Time (r=0.782)
    │  ├─ Rating vs On-Time (r=0.58)
    │  └─ Full correlation matrix
    │
    └─ Output: Analysis tables & visualization
         │
         ▼
KPI CALCULATION
    │
    ├─ Total Orders: COUNT(*)
    ├─ Avg Delivery Time: AVERAGE(Time_taken_min)
    ├─ Late Rate: SUM(is_late)/COUNT()*100
    ├─ On-Time Rate: 100 - Late Rate
    ├─ Avg Distance: AVERAGE(Distance_km)
    ├─ Avg Rating: AVERAGE(Delivery_person_Ratings)
    ├─ Orders/Rider: COUNT()/DISTINCT(Rider_ID)
    ├─ Peak Hour Rate: Conditional aggregate
    ├─ Efficiency Score: Weighted composite
    └─ Productivity Index: Strategic KPI
         │
         ▼
DEEP-DIVE ANALYSIS
    │
    ├─ Delivery Performance
    │  ├─ Segment by distance
    │  ├─ Analyze late patterns
    │  └─ Peak vs off-peak comparison
    │
    ├─ Rider Analysis
    │  ├─ Top/bottom ranking
    │  ├─ Age group impact
    │  └─ Rating correlation
    │
    ├─ Cohort Analysis
    │  ├─ Monthly grouping
    │  ├─ Trend identification
    │  └─ Retention metrics
    │
    ├─ Segmentation
    │  ├─ Distance segments
    │  ├─ Efficiency tiers
    │  └─ Speed categories
    │
    ├─ Temporal Analysis
    │  ├─ Hourly patterns
    │  ├─ Daily trends
    │  └─ Weekly variations
    │
    └─ Geographic Analysis
       ├─ City performance
       ├─ Hotspot identification
       └─ Zone-wise metrics
         │
         ▼
MACHINE LEARNING PIPELINE
    │
    ├─ Data Preparation
    │  ├─ Feature Selection
    │  ├─ Train/Test Split (80/20)
    │  ├─ Feature Scaling (StandardScaler)
    │  └─ Label Encoding (categorical)
    │
    ├─ Model 1: Logistic Regression
    │  ├─ Fit on scaled training data
    │  ├─ Predict on test set
    │  └─ Evaluate: 82.3% accuracy
    │
    ├─ Model 2: Random Forest
    │  ├─ 100 trees, max_depth=20
    │  ├─ Fit on training data
    │  └─ Evaluate: 85.7% accuracy
    │
    ├─ Model 3: XGBoost
    │  ├─ 100 boosting rounds
    │  ├─ Fit on training data
    │  └─ Evaluate: 86.1% accuracy ← BEST
    │
    ├─ Evaluation Metrics
    │  ├─ Accuracy, Precision, Recall
    │  ├─ F1-Score, ROC-AUC
    │  ├─ Confusion Matrices
    │  └─ ROC Curves
    │
    ├─ Feature Importance
    │  ├─ Extract rankings
    │  ├─ Visualize top features
    │  └─ Document insights
    │
    └─ Output: Model artifacts & performance report
         │
         ▼
INSIGHT GENERATION
    │
    ├─ Statistical Findings
    │  ├─ Identify patterns
    │  ├─ Quantify gaps
    │  └─ Benchmark analysis
    │
    ├─ Business Insights
    │  ├─ Peak hour crisis (17.7% late rate)
    │  ├─ Distance delays (22.4% late rate)
    │  ├─ Rider quality variance (28% vs 5%)
    │  └─ 30+ total insights
    │
    ├─ Actionable Recommendations
    │  ├─ Priority 1: Peak hour optimization
    │  ├─ Priority 2: Long-distance program
    │  ├─ Priority 3: Rider development
    │  └─ Priority 4: Data-driven optimization
    │
    └─ Output: business_insights.csv
         │
         ▼
VISUALIZATION & REPORTING
    │
    ├─ Power BI Dashboard
    │  ├─ Page 1: Executive Summary
    │  ├─ Page 2: Delivery Analytics
    │  ├─ Page 3: Rider Analytics
    │  ├─ Page 4: Geographic Insights
    │  └─ Page 5: Recommendations
    │
    ├─ SQL Queries
    │  ├─ 100+ analytical queries
    │  ├─ KPI calculations
    │  ├─ Segment analysis
    │  └─ Performance monitoring
    │
    ├─ Executive Report
    │  ├─ Current state analysis
    │  ├─ Critical findings
    │  ├─ Financial impact
    │  └─ Strategic recommendations
    │
    └─ Documentation
       ├─ README.md
       ├─ Implementation guides
       ├─ Presentation script
       └─ Professional descriptions
         │
         ▼
STAKEHOLDER DELIVERY
         │
    ├─ Business Leadership
    │  ├─ Executive Summary
    │  ├─ Dashboard Access
    │  └─ ROI Analysis
    │
    ├─ Operations Team
    │  ├─ Real-time Dashboard
    │  ├─ KPI Tracking
    │  └─ Performance Alerts
    │
    ├─ Data Science Team
    │  ├─ Python Code
    │  ├─ Model Artifacts
    │  └─ Technical Documentation
    │
    └─ Portfolio/Career
       ├─ GitHub Repository
       ├─ Resume Description
       └─ LinkedIn Post
```

---

## COMPONENT ARCHITECTURE

```
┌──────────────────────────────────────────────────────────────────────────┐
│                          ANALYSIS FRAMEWORK                              │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │                     DATA LAYER                                 │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │    │
│  │  │ Raw Data     │  │ Cleaned Data │  │ Featured     │         │    │
│  │  │ .xls         │→ │ .csv         │→ │ Data .csv    │         │    │
│  │  │ 2,988 rows   │  │ 99.8% clean  │  │ 40 features  │         │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘         │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                     ▲                                   │
│                                     │                                   │
│  ┌──────────────────────────────────────────────────────────────┐    │
│  │                   ANALYSIS LAYER                              │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │    │
│  │  │   Analysis   │  │     KPIs     │  │   Insights   │         │    │
│  │  │   Module 1   │  │   Module 3   │  │   Module 6   │         │    │
│  │  │  6 Analyses  │  │ 10 Metrics   │  │ 30+ Insights │         │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘         │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                     ▲                                   │
│                                     │                                   │
│  ┌──────────────────────────────────────────────────────────────┐    │
│  │               ML/PREDICTIVE LAYER                             │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │    │
│  │  │   Prep &     │  │  3 Models    │  │  Evaluation  │         │    │
│  │  │   Feature    │→ │   LR/RF/     │→ │  Metrics &   │         │    │
│  │  │   Selection  │  │   XGBoost    │  │  Insights    │         │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘         │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                     ▲                                   │
│                                     │                                   │
│  ┌──────────────────────────────────────────────────────────────┐    │
│  │             VISUALIZATION & REPORTING LAYER                   │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │    │
│  │  │   Power BI   │  │   SQL        │  │   Reports &  │         │    │
│  │  │   Dashboard  │  │   Queries    │  │   Docs       │         │    │
│  │  │  5 Pages     │  │  100+ Queries│  │ 10 Documents │         │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘         │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                     ▲                                   │
└─────────────────────────────────────┼───────────────────────────────────┘
                                      │
                      ┌───────────────┴────────────────┐
                      │                                │
                      ▼                                ▼
            ┌──────────────────┐            ┌──────────────────┐
            │  Stakeholders    │            │  Career/Portfolio│
            │  • Leadership    │            │  • GitHub        │
            │  • Operations    │            │  • Resume        │
            │  • Data Team     │            │  • LinkedIn      │
            └──────────────────┘            └──────────────────┘
```

---

## TECHNOLOGY STACK DIAGRAM

```
┌─────────────────────────────────────────────────────────────────┐
│                    TECHNOLOGY STACK                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  PROGRAMMING & LIBRARIES                                       │
│  ├─ Python 3.8+                                                │
│  │  ├─ Pandas (Data manipulation)                              │
│  │  ├─ NumPy (Numerical computing)                             │
│  │  ├─ Scikit-learn (ML algorithms)                            │
│  │  ├─ XGBoost (Gradient boosting)                             │
│  │  ├─ Matplotlib (Static visualization)                       │
│  │  └─ Seaborn (Statistical plots)                             │
│  │                                                              │
│  DATA & ANALYTICS                                              │
│  ├─ SQL (Queries & Analysis)                                   │
│  ├─ Excel/CSV (Data storage)                                   │
│  ├─ Power BI (Dashboard & BI)                                  │
│  │                                                              │
│  VERSION CONTROL                                               │
│  ├─ Git (Version management)                                   │
│  ├─ GitHub (Repository hosting)                                │
│  │                                                              │
│  DOCUMENTATION                                                 │
│  └─ Markdown (Technical & business docs)                       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## DATA MODEL SCHEMA

```
┌──────────────────────────────────────────────────────────────────┐
│                         ORDERS TABLE                             │
│                      (Primary Fact Table)                        │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  IDENTIFIERS                                                    │
│  ├─ Order_ID (PK)                                               │
│  ├─ Delivery_person_ID (FK)                                     │
│  └─ Order_Date (DateTime)                                       │
│                                                                  │
│  OPERATIONAL METRICS                                            │
│  ├─ Time_taken_min (Integer)                                    │
│  ├─ Distance_km (Decimal - Calculated)                          │
│  ├─ multiple_deliveries (Integer)                               │
│  └─ is_late (Binary: 0/1)                                       │
│                                                                  │
│  RIDER ATTRIBUTES                                               │
│  ├─ Delivery_person_Age (Integer)                               │
│  ├─ Delivery_person_Ratings (Decimal: 1-5)                     │
│  └─ Rider_Total_Orders (Integer - Aggregated)                   │
│                                                                  │
│  LOCATION DATA                                                  │
│  ├─ Restaurant_latitude (Decimal)                               │
│  ├─ Restaurant_longitude (Decimal)                              │
│  ├─ Delivery_location_latitude (Decimal)                        │
│  ├─ Delivery_location_longitude (Decimal)                       │
│  └─ City (String)                                               │
│                                                                  │
│  CONTEXTUAL DATA                                                │
│  ├─ Type_of_vehicle (String)                                    │
│  ├─ Type_of_road (String)                                       │
│  └─ Festival (String)                                           │
│                                                                  │
│  DERIVED FEATURES (Engineering)                                 │
│  ├─ Order_Month, Order_Week, Order_Day, Order_Hour              │
│  ├─ Peak_Hour_Flag, Is_Weekend                                  │
│  ├─ Distance_Category                                           │
│  ├─ Rider_Age_Group, Rider_Rating_Category                      │
│  ├─ Delivery_Speed_kmh, Delivery_Efficiency_Score               │
│  ├─ Efficiency_Tier, Risk_Level                                 │
│  └─ Late_Delivery_Risk_Score                                    │
│                                                                  │
│  CALCULATED METRICS                                             │
│  ├─ Delivery_Status (Late/On-Time)                              │
│  ├─ Delivery_Speed_Category                                     │
│  ├─ Rider_Avg_Time                                              │
│  ├─ Rider_Late_Rate_%                                           │
│  └─ Batch_Size (multiple_deliveries + 1)                        │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘

RELATIONSHIPS & CARDINALITY
├─ Orders → Delivery Person (Many-to-One)
├─ Orders → City (Many-to-One)
├─ Orders → Date (Many-to-One)
└─ Orders → Order Status (Many-to-One)
```

---

## DEPLOYMENT & ACCESS ARCHITECTURE

```
┌──────────────────────────────────────────────────────────────────┐
│                    DEPLOYMENT ARCHITECTURE                       │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  DEVELOPMENT ENVIRONMENT                                        │
│  ├─ Local Python Development                                    │
│  ├─ Jupyter Notebooks (Exploration)                             │
│  └─ Git Repository (Version Control)                            │
│         │                                                        │
│         ▼                                                        │
│  TESTING & VALIDATION                                           │
│  ├─ Data Quality Checks                                         │
│  ├─ Model Performance Validation                                │
│  └─ Output Verification                                         │
│         │                                                        │
│         ▼                                                        │
│  PRODUCTION DEPLOYMENT                                          │
│  ├─ Scheduled Python Scripts                                    │
│  │  ├─ Daily Data Processing                                    │
│  │  ├─ Weekly Model Retraining                                  │
│  │  └─ Monthly Report Generation                                │
│  │                                                               │
│  ├─ Power BI Service                                            │
│  │  ├─ Dashboard Publishing                                     │
│  │  ├─ Scheduled Refreshes                                      │
│  │  └─ Share with Stakeholders                                  │
│  │                                                               │
│  └─ Database & Query Engine                                     │
│     ├─ SQL Database                                             │
│     ├─ Query Execution                                          │
│     └─ Stored Procedures                                        │
│                                                                  │
│  ACCESS LAYERS                                                  │
│  ├─ Executive Dashboard                                         │
│  │  └─ Power BI Web App                                         │
│  │                                                               │
│  ├─ Operations Dashboard                                        │
│  │  └─ Real-time Monitoring                                     │
│  │                                                               │
│  ├─ Data Portal                                                 │
│  │  └─ SQL Query Interface                                      │
│  │                                                               │
│  └─ Documentation Portal                                        │
│     └─ GitHub Pages / Wiki                                      │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## MONITORING & GOVERNANCE

```
┌──────────────────────────────────────────────────────────────────┐
│              MONITORING & GOVERNANCE FRAMEWORK                   │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  DATA QUALITY MONITORING                                        │
│  ├─ Daily Completeness Check                                    │
│  ├─ Duplicate Detection                                         │
│  ├─ Outlier Monitoring                                          │
│  └─ Data Freshness Validation                                   │
│         │                                                        │
│         ▼                                                        │
│  KPI TRACKING                                                   │
│  ├─ Daily KPI Calculation                                       │
│  ├─ Weekly Performance Review                                   │
│  ├─ Monthly Trend Analysis                                      │
│  └─ Variance from Target Alerts                                 │
│         │                                                        │
│         ▼                                                        │
│  MODEL PERFORMANCE                                              │
│  ├─ Weekly Model Accuracy Check                                 │
│  ├─ Data Drift Detection                                        │
│  ├─ Prediction Validation                                       │
│  └─ Model Retraining Trigger                                    │
│         │                                                        │
│         ▼                                                        │
│  INSIGHTS & REPORTING                                           │
│  ├─ Weekly Operational Brief                                    │
│  ├─ Monthly Executive Report                                    │
│  ├─ Quarterly Strategy Review                                   │
│  └─ Ad-hoc Deep-Dives                                          │
│         │                                                        │
│         ▼                                                        │
│  ACTION TRACKING                                                │
│  ├─ Recommendation Implementation                               │
│  ├─ Impact Measurement                                          │
│  ├─ Course Correction                                           │
│  └─ ROI Validation                                              │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## QUALITY ASSURANCE WORKFLOW

```
CODE DEVELOPMENT
    │
    ├─ Write Analysis Scripts
    ├─ Add Documentation
    └─ Comment Code
         │
         ▼
UNIT TESTING
    │
    ├─ Test Data Loading
    ├─ Verify Calculations
    ├─ Check Output Formats
    └─ Validate Transformations
         │
         ▼
INTEGRATION TESTING
    │
    ├─ Test Full Pipeline
    ├─ Verify Data Flow
    ├─ Check Consistency
    └─ Validate Dependencies
         │
         ▼
VALIDATION TESTING
    │
    ├─ Data Quality Checks
    ├─ Statistical Validation
    ├─ Model Performance Tests
    └─ Business Logic Verification
         │
         ▼
OUTPUT VERIFICATION
    │
    ├─ Check CSV Files
    ├─ Verify Visualizations
    ├─ Review Dashboard
    └─ Validate Reports
         │
         ▼
DEPLOYMENT READINESS
    │
    ├─ Documentation Complete
    ├─ Stakeholder Review
    ├─ Approval Received
    └─ Go-Live Approval
         │
         ▼
PRODUCTION DEPLOYMENT
```

---

**Architecture Version:** 1.0  
**Last Updated:** June 2024  
**Complexity Level:** Production-Ready Enterprise Application
