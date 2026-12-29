-- Active: 1798541698725@@localhost@3306@logitrack
USE logitrack;
SELECT 'warehouses' AS table_name, COUNT(*) AS row_count FROM warehouses
UNION ALL SELECT 'drivers', COUNT(*) FROM drivers
UNION ALL SELECT 'vehicles', COUNT(*) FROM vehicles
UNION ALL SELECT 'routes', COUNT(*) FROM routes
UNION ALL SELECT 'shipments', COUNT(*) FROM shipments
UNION ALL SELECT 'deliveries', COUNT(*) FROM deliveries
UNION ALL SELECT 'feedback', COUNT(*) FROM feedback;
-- ============================================================
-- 1. Overall Delivery Performance (Aggregations + LEFT JOIN + CASE)
-- ============================================================
SELECT
    COUNT(DISTINCT s.shipment_id) AS total_shipments,
    COUNT(DISTINCT d.delivery_id) AS total_deliveries,
    ROUND(AVG(CASE WHEN d.delay_hours >= 0 THEN d.delay_hours END), 2) AS avg_delay_hours,
    ROUND(AVG(f.rating), 2) AS avg_customer_rating,
    ROUND(
        100.0 * SUM(CASE WHEN d.status = 'Delivered' OR d.delay_hours <= 0 THEN 1 ELSE 0 END)
        / NULLIF(COUNT(d.delivery_id), 0),
        2
    ) AS delivery_success_rate_pct
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN feedback f ON d.delivery_id = f.delivery_id;


-- ============================================================
-- 2. Average Delay by Route Type (INNER JOIN + GROUP BY + HAVING)
-- ============================================================
SELECT
    r.route_type,
    COUNT(d.delivery_id) AS total_deliveries,
    ROUND(AVG(d.delay_hours), 2) AS avg_delay_hours
FROM deliveries d
INNER JOIN shipments s ON d.shipment_id = s.shipment_id
INNER JOIN routes r ON s.route_id = r.route_id
WHERE d.delay_hours IS NOT NULL
GROUP BY r.route_type
HAVING COUNT(d.delivery_id) >= 5
ORDER BY avg_delay_hours DESC;


-- ============================================================
-- 3. Top Performing Drivers (CTE + Window Function RANK())
-- ============================================================
WITH driver_stats AS (
    SELECT
        dr.driver_id,
        dr.name AS driver_name,
        dr.experience,
        COUNT(d.delivery_id) AS total_deliveries,
        ROUND(AVG(f.rating), 2) AS avg_customer_rating,
        ROUND(AVG(d.delay_hours), 2) AS avg_delay_hours
    FROM drivers dr
    INNER JOIN shipments s ON dr.driver_id = s.driver_id
    INNER JOIN deliveries d ON s.shipment_id = d.shipment_id
    LEFT JOIN feedback f ON d.delivery_id = f.delivery_id
    GROUP BY dr.driver_id, dr.name, dr.experience
    HAVING COUNT(d.delivery_id) >= 5
)
SELECT
    driver_id,
    driver_name,
    experience,
    total_deliveries,
    avg_customer_rating,
    avg_delay_hours,
    RANK() OVER (ORDER BY avg_customer_rating DESC, avg_delay_hours ASC) AS performance_rank
FROM driver_stats
ORDER BY performance_rank ASC
LIMIT 10;


-- ============================================================
-- 4. Delivery Performance by Warehouse (LEFT JOIN + Aggregations)
-- ============================================================
SELECT
    w.warehouse_id,
    w.name AS warehouse_name,
    w.city,
    COUNT(d.delivery_id) AS total_deliveries,
    ROUND(AVG(d.delay_hours), 2) AS avg_delay_hours,
    ROUND(
        100.0 * SUM(CASE WHEN d.delay_hours <= 0 THEN 1 ELSE 0 END)
        / NULLIF(COUNT(d.delivery_id), 0),
        2
    ) AS on_time_pct
FROM warehouses w
LEFT JOIN shipments s ON w.warehouse_id = s.warehouse_id
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
GROUP BY w.warehouse_id, w.name, w.city
ORDER BY on_time_pct DESC;


-- ============================================================
-- 5. Monthly Delivery Trends (Using featured delivery_month)
-- ============================================================
SELECT
    delivery_month,
    COUNT(delivery_id) AS total_deliveries,
    SUM(CASE WHEN delay_hours > 0 THEN 1 ELSE 0 END) AS delayed_deliveries,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours
FROM deliveries
WHERE delivery_month IS NOT NULL
GROUP BY delivery_month
ORDER BY FIELD(
    delivery_month,
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
);


-- ============================================================
-- 6. Vehicle Utilization (Subquery for Share of Shipments)
-- ============================================================
SELECT
    v.vehicle_type,
    COUNT(DISTINCT v.vehicle_id) AS vehicle_count,
    COUNT(s.shipment_id) AS total_shipments,
    ROUND(AVG(s.weight_kg), 2) AS avg_weight_kg,
    ROUND(AVG(v.capacity_kg), 2) AS avg_capacity_kg,
    ROUND(
        100.0 * COUNT(s.shipment_id)
        / NULLIF((SELECT COUNT(*) FROM shipments), 0),
        2
    ) AS share_of_shipments_pct
FROM vehicles v
LEFT JOIN shipments s ON v.vehicle_id = s.vehicle_id
GROUP BY v.vehicle_type
ORDER BY total_shipments DESC;


-- ============================================================
-- 7. Rating by Delivery Status (INNER JOIN + GROUP BY)
-- ============================================================
SELECT
    d.status,
    COUNT(f.rating) AS rating_count,
    ROUND(AVG(f.rating), 2) AS avg_rating,
    MIN(f.rating) AS min_rating,
    MAX(f.rating) AS max_rating
FROM deliveries d
INNER JOIN feedback f ON d.delivery_id = f.delivery_id
WHERE f.rating IS NOT NULL
GROUP BY d.status
ORDER BY avg_rating DESC;


-- ============================================================
-- 8. Delay Analysis by Distance Category (CTE + Aggregations)
-- ============================================================
WITH route_delays AS (
    SELECT
        d.delay_hours
    FROM deliveries d
    INNER JOIN shipments s ON d.shipment_id = s.shipment_id
    INNER JOIN routes r ON s.route_id = r.route_id
    WHERE d.delay_hours IS NOT NULL
)
SELECT
    COUNT(*) AS total_deliveries,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours,
    ROUND(MAX(delay_hours), 2) AS max_delay_hours
FROM route_delays
ORDER BY avg_delay_hours DESC;


-- ============================================================
-- 9. Driver Performance by Experience Level (LEFT JOIN + GROUP BY)
-- ============================================================
SELECT
    dr.experience_level,
    COUNT(DISTINCT dr.driver_id) AS driver_count,
    COUNT(d.delivery_id) AS total_deliveries,
    ROUND(AVG(d.delay_hours), 2) AS avg_delay_hours,
    ROUND(AVG(f.rating), 2) AS avg_customer_rating
FROM drivers dr
LEFT JOIN shipments s ON dr.driver_id = s.driver_id
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN feedback f ON d.delivery_id = f.delivery_id
WHERE dr.experience_level IS NOT NULL
GROUP BY dr.experience_level
ORDER BY avg_customer_rating DESC;


-- ============================================================
-- 10. Day of Week Analysis (Window Function for Overall Share)
-- ============================================================
SELECT
    delivery_day_of_week,
    COUNT(delivery_id) AS total_deliveries,
    ROUND(AVG(delay_hours), 2) AS avg_delay_hours,
    ROUND(
        100.0 * COUNT(delivery_id) / SUM(COUNT(delivery_id)) OVER (),
        2
    ) AS pct_of_total_deliveries
FROM deliveries
WHERE delivery_day_of_week IS NOT NULL
GROUP BY delivery_day_of_week
ORDER BY FIELD(
    delivery_day_of_week,
    'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
);