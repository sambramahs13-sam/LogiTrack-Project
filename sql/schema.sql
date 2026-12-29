-- Create the database 
DROP DATABASE IF EXISTS logitrack;
CREATE DATABASE logitrack;
USE logitrack;
-- 1. Warehouses (Parent table)
CREATE TABLE IF NOT EXISTS warehouses (
    warehouse_id INT PRIMARY KEY,
    name         VARCHAR(100),
    city         VARCHAR(100),
    state        VARCHAR(100),
    capacity     INT
);

-- 2. Drivers (Parent table)
CREATE TABLE IF NOT EXISTS drivers (
    driver_id    INT PRIMARY KEY,
    name         VARCHAR(100),
    experience   INT,
    rating       FLOAT,
    join_date    DATE,
    experience_level   VARCHAR(20)
);

-- 3. Vehicles (Parent table)
CREATE TABLE IF NOT EXISTS vehicles (
    vehicle_id   INT PRIMARY KEY,
    vehicle_type VARCHAR(50),
    capacity_kg  INT,
    fuel_type    VARCHAR(50),
    status       VARCHAR(50)
);

-- 4. Routes (Parent table)
CREATE TABLE IF NOT EXISTS routes (
    route_id     INT PRIMARY KEY,
    origin_city  VARCHAR(100),
    dest_city    VARCHAR(100),
    distance_km  FLOAT,
    route_type   VARCHAR(50)
);

-- 5. Shipments (Links to warehouses, drivers, vehicles, routes)
CREATE TABLE IF NOT EXISTS shipments (
    shipment_id  INT PRIMARY KEY,
    warehouse_id INT,
    driver_id    INT,
    vehicle_id   INT,
    route_id     INT,
    shipment_dt  DATETIME,
    weight_kg    FLOAT,
    priority     VARCHAR(50),
    weight_category  VARCHAR(20),
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id),
    FOREIGN KEY (driver_id)    REFERENCES drivers(driver_id),
    FOREIGN KEY (vehicle_id)   REFERENCES vehicles(vehicle_id),
    FOREIGN KEY (route_id)     REFERENCES routes(route_id)
);

-- 6. Deliveries (Links to shipments)
CREATE TABLE IF NOT EXISTS deliveries (
    delivery_id  INT PRIMARY KEY,
    shipment_id  INT,
    actual_dt    DATETIME,
    status       VARCHAR(50),
    delay_hours  FLOAT,
    delivery_days        INT,
    is_delayed           BOOLEAN,
    delivery_month       VARCHAR(20),
    delivery_day_of_week VARCHAR(20),
    delivery_hour        INT,
    FOREIGN KEY (shipment_id) REFERENCES shipments(shipment_id)
);

-- 7. Feedback (Links to deliveries)
CREATE TABLE IF NOT EXISTS feedback (
    feedback_id  INT PRIMARY KEY,
    delivery_id  INT,
    rating       INT,
    comment      TEXT,
    feedback_dt  DATE,
    FOREIGN KEY (delivery_id) REFERENCES deliveries(delivery_id)
);
