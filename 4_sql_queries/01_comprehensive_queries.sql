-- ============================================================================
-- BANGALORE FOOD DELIVERY ORDERS - SQL QUERIES
-- Comprehensive SQL for KPI calculations, analysis, and reporting
-- ============================================================================

-- ============================================================================
-- 1. BASIC KPI QUERIES
-- ============================================================================

-- 1.1 Total Orders
SELECT COUNT(*) as Total_Orders
FROM orders;

-- 1.2 Average Delivery Time
SELECT 
    AVG(Time_taken_min) as Avg_Delivery_Time_Minutes,
    MEDIAN(Time_taken_min) as Median_Delivery_Time,
    MIN(Time_taken_min) as Min_Time,
    MAX(Time_taken_min) as Max_Time,
    STDDEV(Time_taken_min) as Std_Dev_Time
FROM orders;

-- 1.3 Late Delivery Percentage
SELECT 
    COUNT(*) as Total_Orders,
    SUM(is_late) as Late_Orders,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Delivery_Percentage,
    ROUND((COUNT(*) - SUM(is_late)) * 100.0 / COUNT(*), 2) as On_Time_Delivery_Percentage
FROM orders;

-- 1.4 Average Distance Travelled
SELECT 
    ROUND(AVG(SQRT(
        POWER(RADIANS(Restaurant_latitude - Delivery_location_latitude) * 111.32, 2) +
        POWER(RADIANS(Restaurant_longitude - Delivery_location_longitude) * 111.32 * COS(RADIANS(Restaurant_latitude)), 2)
    )), 2) as Avg_Distance_km,
    ROUND(MIN(SQRT(
        POWER(RADIANS(Restaurant_latitude - Delivery_location_latitude) * 111.32, 2) +
        POWER(RADIANS(Restaurant_longitude - Delivery_location_longitude) * 111.32 * COS(RADIANS(Restaurant_latitude)), 2)
    )), 2) as Min_Distance,
    ROUND(MAX(SQRT(
        POWER(RADIANS(Restaurant_latitude - Delivery_location_latitude) * 111.32, 2) +
        POWER(RADIANS(Restaurant_longitude - Delivery_location_longitude) * 111.32 * COS(RADIANS(Restaurant_latitude)), 2)
    )), 2) as Max_Distance
FROM orders;

-- 1.5 Average Rider Rating
SELECT 
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rider_Rating,
    ROUND(MIN(Delivery_person_Ratings), 2) as Min_Rating,
    ROUND(MAX(Delivery_person_Ratings), 2) as Max_Rating,
    ROUND(STDDEV(Delivery_person_Ratings), 2) as Std_Dev_Rating
FROM orders;

-- 1.6 Orders Per Rider (Productivity)
SELECT 
    COUNT(*) / COUNT(DISTINCT Delivery_person_ID) as Avg_Orders_Per_Rider,
    COUNT(DISTINCT Delivery_person_ID) as Total_Active_Riders,
    COUNT(*) as Total_Orders
FROM orders;

-- ============================================================================
-- 2. DELIVERY PERFORMANCE ANALYSIS
-- ============================================================================

-- 2.1 Late Delivery by Distance Category
SELECT 
    CASE 
        WHEN Distance_km <= 5 THEN 'Very Short'
        WHEN Distance_km <= 10 THEN 'Short'
        WHEN Distance_km <= 20 THEN 'Medium'
        ELSE 'Long'
    END as Distance_Category,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Delivery_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate_Percent,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating
FROM orders
GROUP BY 
    CASE 
        WHEN Distance_km <= 5 THEN 'Very Short'
        WHEN Distance_km <= 10 THEN 'Short'
        WHEN Distance_km <= 20 THEN 'Medium'
        ELSE 'Long'
    END
ORDER BY Distance_Category;

-- 2.2 Correlation: Distance vs Delivery Time
SELECT 
    CORR(Distance_km, Time_taken_min) as Distance_Time_Correlation
FROM orders;

-- 2.3 Late Deliveries - Root Cause by Distance
SELECT 
    CASE 
        WHEN Distance_km <= 5 THEN 'Very Short'
        WHEN Distance_km <= 10 THEN 'Short'
        WHEN Distance_km <= 20 THEN 'Medium'
        ELSE 'Long'
    END as Distance_Category,
    is_late,
    COUNT(*) as Count,
    ROUND(AVG(Time_taken_min), 2) as Avg_Time,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating
FROM orders
GROUP BY 
    CASE 
        WHEN Distance_km <= 5 THEN 'Very Short'
        WHEN Distance_km <= 10 THEN 'Short'
        WHEN Distance_km <= 20 THEN 'Medium'
        ELSE 'Long'
    END,
    is_late
ORDER BY Distance_Category, is_late;

-- ============================================================================
-- 3. PEAK HOUR ANALYSIS
-- ============================================================================

-- 3.1 Hourly Performance
SELECT 
    EXTRACT(HOUR FROM Order_Date) as Order_Hour,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Delivery_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate_Percent,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating
FROM orders
GROUP BY EXTRACT(HOUR FROM Order_Date)
ORDER BY Order_Hour;

-- 3.2 Peak Hours vs Off-Peak (Peak: 12-2pm, 6-9pm)
SELECT 
    CASE 
        WHEN EXTRACT(HOUR FROM Order_Date) IN (12, 13, 14, 18, 19, 20, 21) THEN 'Peak'
        ELSE 'Off-Peak'
    END as Time_Period,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate_Percent,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating
FROM orders
GROUP BY 
    CASE 
        WHEN EXTRACT(HOUR FROM Order_Date) IN (12, 13, 14, 18, 19, 20, 21) THEN 'Peak'
        ELSE 'Off-Peak'
    END;

-- ============================================================================
-- 4. RIDER PERFORMANCE ANALYSIS
-- ============================================================================

-- 4.1 Top 10 Performing Riders
SELECT TOP 10
    Delivery_person_ID,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Delivery_Time,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate_Percent,
    ROUND(AVG(CASE 
        WHEN Distance_km > 0 AND Time_taken_min > 0 
        THEN (Distance_km / Time_taken_min * 60)
        ELSE 0 
    END), 2) as Avg_Speed_kmh
FROM orders
GROUP BY Delivery_person_ID
ORDER BY Avg_Rating DESC;

-- 4.2 Bottom 10 Riders by On-Time Performance
SELECT TOP 10
    Delivery_person_ID,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate_Percent
FROM orders
GROUP BY Delivery_person_ID
HAVING COUNT(*) >= 5  -- Minimum 5 deliveries for fair evaluation
ORDER BY Late_Rate_Percent DESC;

-- 4.3 Rider Age Group Performance
SELECT 
    CASE 
        WHEN Delivery_person_Age < 25 THEN '18-25'
        WHEN Delivery_person_Age < 35 THEN '26-35'
        WHEN Delivery_person_Age < 45 THEN '36-45'
        WHEN Delivery_person_Age < 55 THEN '46-55'
        ELSE '55+'
    END as Age_Group,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Time,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate_Percent
FROM orders
GROUP BY 
    CASE 
        WHEN Delivery_person_Age < 25 THEN '18-25'
        WHEN Delivery_person_Age < 35 THEN '26-35'
        WHEN Delivery_person_Age < 45 THEN '36-45'
        WHEN Delivery_person_Age < 55 THEN '46-55'
        ELSE '55+'
    END
ORDER BY Age_Group;

-- 4.4 Rider Rating Distribution
SELECT 
    CASE 
        WHEN Delivery_person_Ratings >= 4.5 THEN 'Excellent (4.5-5.0)'
        WHEN Delivery_person_Ratings >= 4.0 THEN 'Good (4.0-4.4)'
        WHEN Delivery_person_Ratings >= 3.0 THEN 'Average (3.0-3.9)'
        ELSE 'Poor (<3.0)'
    END as Rating_Category,
    COUNT(*) as Total_Orders,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate_Percent
FROM orders
GROUP BY 
    CASE 
        WHEN Delivery_person_Ratings >= 4.5 THEN 'Excellent (4.5-5.0)'
        WHEN Delivery_person_Ratings >= 4.0 THEN 'Good (4.0-4.4)'
        WHEN Delivery_person_Ratings >= 3.0 THEN 'Average (3.0-3.9)'
        ELSE 'Poor (<3.0)'
    END;

-- ============================================================================
-- 5. COHORT ANALYSIS (MONTHLY)
-- ============================================================================

-- 5.1 Monthly Cohort Analysis
SELECT 
    YEAR(Order_Date) as Year,
    MONTH(Order_Date) as Month,
    COUNT(*) as Total_Orders,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate_Percent,
    ROUND(AVG(Time_taken_min), 2) as Avg_Delivery_Time,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating,
    COUNT(DISTINCT Delivery_person_ID) as Active_Riders
FROM orders
GROUP BY YEAR(Order_Date), MONTH(Order_Date)
ORDER BY Year, Month;

-- 5.2 Year-over-Year Comparison
SELECT 
    MONTH(Order_Date) as Month,
    YEAR(Order_Date) as Year,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate
FROM orders
GROUP BY MONTH(Order_Date), YEAR(Order_Date)
ORDER BY Month, Year;

-- ============================================================================
-- 6. SEGMENTATION ANALYSIS
-- ============================================================================

-- 6.1 Delivery Type Segmentation
SELECT 
    Type_of_vehicle,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating
FROM orders
GROUP BY Type_of_vehicle
ORDER BY Late_Rate DESC;

-- 6.2 Road Type Segmentation
SELECT 
    Type_of_road,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate,
    ROUND(AVG(Distance_km), 2) as Avg_Distance
FROM orders
GROUP BY Type_of_road
ORDER BY Late_Rate DESC;

-- 6.3 Multiple Deliveries Impact
SELECT 
    CASE 
        WHEN multiple_deliveries = 0 THEN 'Single Delivery'
        ELSE 'Multiple Deliveries'
    END as Delivery_Type,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating
FROM orders
GROUP BY 
    CASE 
        WHEN multiple_deliveries = 0 THEN 'Single Delivery'
        ELSE 'Multiple Deliveries'
    END;

-- ============================================================================
-- 7. GEOGRAPHIC ANALYSIS
-- ============================================================================

-- 7.1 City Performance
SELECT 
    City,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Delivery_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate_Percent,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating,
    COUNT(DISTINCT Delivery_person_ID) as Active_Riders
FROM orders
GROUP BY City
ORDER BY Total_Orders DESC;

-- 7.2 Festival Impact
SELECT 
    Festival,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating
FROM orders
GROUP BY Festival
ORDER BY Late_Rate DESC;

-- ============================================================================
-- 8. DAY OF WEEK ANALYSIS
-- ============================================================================

-- 8.1 Delivery Performance by Day of Week
SELECT 
    DATENAME(DW, Order_Date) as Day_Of_Week,
    DATEPART(WEEKDAY, Order_Date) as Day_Number,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating
FROM orders
GROUP BY DATENAME(DW, Order_Date), DATEPART(WEEKDAY, Order_Date)
ORDER BY Day_Number;

-- 8.2 Weekend vs Weekday
SELECT 
    CASE 
        WHEN DATEPART(WEEKDAY, Order_Date) IN (6, 7) THEN 'Weekend'
        ELSE 'Weekday'
    END as Day_Type,
    COUNT(*) as Total_Orders,
    ROUND(AVG(Time_taken_min), 2) as Avg_Time,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating
FROM orders
GROUP BY 
    CASE 
        WHEN DATEPART(WEEKDAY, Order_Date) IN (6, 7) THEN 'Weekend'
        ELSE 'Weekday'
    END;

-- ============================================================================
-- 9. ADVANCED KPI QUERIES
-- ============================================================================

-- 9.1 On-Time Delivery by Multiple Dimensions
SELECT 
    City,
    Type_of_vehicle,
    CASE 
        WHEN Delivery_person_Ratings >= 4.0 THEN 'Premium'
        ELSE 'Standard'
    END as Rider_Tier,
    COUNT(*) as Orders,
    ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) as Late_Rate
FROM orders
GROUP BY City, Type_of_vehicle, 
    CASE 
        WHEN Delivery_person_Ratings >= 4.0 THEN 'Premium'
        ELSE 'Standard'
    END
ORDER BY City, Late_Rate DESC;

-- 9.2 Delivery Efficiency Score Calculation
SELECT TOP 20
    Delivery_person_ID,
    ROUND(
        (
            (1 - (AVG(Time_taken_min) - MIN(Time_taken_min) OVER ()) / 
                (MAX(Time_taken_min) OVER () - MIN(Time_taken_min) OVER ()) * 0.3)
            +
            ((AVG(CASE 
                WHEN Distance_km > 0 AND Time_taken_min > 0 
                THEN (Distance_km / Time_taken_min * 60)
                ELSE 0 
            END) - MIN(CASE WHEN Distance_km > 0 AND Time_taken_min > 0 
                THEN (Distance_km / Time_taken_min * 60) ELSE 0 END) OVER ()) / 
                (MAX(CASE WHEN Distance_km > 0 AND Time_taken_min > 0 
                    THEN (Distance_km / Time_taken_min * 60) ELSE 0 END) OVER () 
                    - MIN(CASE WHEN Distance_km > 0 AND Time_taken_min > 0 
                        THEN (Distance_km / Time_taken_min * 60) ELSE 0 END) OVER ()) * 0.3)
            +
            (AVG(Delivery_person_Ratings) / 5.0 * 0.4)
        ) * 100,
    2) as Efficiency_Score,
    COUNT(*) as Orders,
    ROUND(AVG(Delivery_person_Ratings), 2) as Avg_Rating
FROM orders
GROUP BY Delivery_person_ID
ORDER BY Efficiency_Score DESC;

-- 9.3 Risk Assessment: Late Delivery Probability
SELECT 
    ROUND(Distance_km, 1) as Distance,
    ROUND(AVG(CASE WHEN is_late = 1 THEN 1 ELSE 0 END) * 100, 2) as Late_Probability,
    COUNT(*) as Sample_Size
FROM orders
WHERE Distance_km IS NOT NULL
GROUP BY ROUND(Distance_km, 1)
ORDER BY Distance;

-- ============================================================================
-- 10. DASHBOARD QUERIES
-- ============================================================================

-- 10.1 Executive Summary - All KPIs
SELECT 
    (SELECT COUNT(*) FROM orders) as Total_Orders,
    (SELECT ROUND(AVG(Time_taken_min), 2) FROM orders) as Avg_Delivery_Time,
    (SELECT ROUND(SUM(is_late) * 100.0 / COUNT(*), 2) FROM orders) as Late_Delivery_Rate,
    (SELECT ROUND(AVG(Delivery_person_Ratings), 2) FROM orders) as Avg_Rating,
    (SELECT COUNT(DISTINCT Delivery_person_ID) FROM orders) as Active_Riders,
    (SELECT ROUND(AVG(Distance_km), 2) FROM orders) as Avg_Distance;

-- 10.2 Performance Scorecard
SELECT 
    'Orders' as Metric, COUNT(*) as Value FROM orders
UNION ALL
SELECT 'On-Time %', ROUND((COUNT(*) - SUM(is_late)) * 100.0 / COUNT(*), 1) FROM orders
UNION ALL
SELECT 'Late %', ROUND(SUM(is_late) * 100.0 / COUNT(*), 1) FROM orders
UNION ALL
SELECT 'Avg Time (min)', ROUND(AVG(Time_taken_min), 1) FROM orders
UNION ALL
SELECT 'Avg Rating', ROUND(AVG(Delivery_person_Ratings), 2) FROM orders;

-- ============================================================================
-- END OF SQL QUERIES
-- ============================================================================
