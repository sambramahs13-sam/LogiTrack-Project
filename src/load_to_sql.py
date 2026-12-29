import pandas as pd
from sqlalchemy import create_engine

# Change 'your_password' to your actual MySQL password
engine = create_engine("mysql+pymysql://root:xxxx@localhost:3306/logitrack")

pd.read_csv("data/cleaned/logitrack_warehouses_cleaned.csv").to_sql("warehouses", engine, if_exists="append", index=False)
pd.read_csv("data/cleaned/logitrack_drivers_featured.csv").to_sql("drivers", engine, if_exists="append", index=False)
pd.read_csv("data/cleaned/logitrack_vehicles_cleaned.csv").to_sql("vehicles", engine, if_exists="append", index=False)
pd.read_csv("data/cleaned/logitrack_routes_featured.csv").to_sql("routes", engine, if_exists="append", index=False)
pd.read_csv("data/cleaned/logitrack_shipments_featured.csv").to_sql("shipments", engine, if_exists="append", index=False)

deliveries = pd.read_csv("data/cleaned/logitrack_deliveries_featured.csv").drop(columns=["shipment_dt"], errors="ignore")
deliveries.to_sql("deliveries", engine, if_exists="append", index=False)

pd.read_csv("data/cleaned/logitrack_feedback_cleaned.csv").to_sql("feedback", engine, if_exists="append", index=False)

print("Done! All 7 tables loaded.")
