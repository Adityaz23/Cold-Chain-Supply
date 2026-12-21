from pathlib import Path
import urllib.parse
import pandas as pd
import urllib
import os
from sqlalchemy import create_engine
from dotenv import load_dotenv

# it is a experiment phase
script_dir = Path(__file__).resolve().parent  # points to experiment phase-0
project_root = script_dir.parents[0]  # Climbs up 1 levels to project root.

load_dotenv(project_root / ".env")

data_path = project_root / "data" / "raw" / "dynamic_supply_chain_logistics_dataset.csv"

db_host = os.getenv("SQL_SERVER_HOST", "localhost")
db_port = os.getenv("SQL_SERVER_PORT", 1433)
db_user = os.getenv("DB_USER", "sa")
db_password = os.getenv("DB_PASSWORD")
db_name = os.getenv("DB_NAME", "ColdChain")
# Load the raw data ->
print(f"Loading CSV file form {data_path}")
df = pd.read_csv(data_path)

# Map clean columns to the messy 2000s legacy enterprise schema.
legacy_mapping = {
    "timestamp": "TS_UTC",
    "vehicle_gps_latitude": "V_LAT",
    "vehicle_gps_longitude": "V_LON",
    "iot_temperature": "IOT_TEMP_VAL_C",
    "cargo_condition_status": "CGO_COND_CD",
    "risk_classification": "RISK_CLS_TXT",
    "delay_probability": "DELAY_PROB_DEC",
    "port_congestion_level": "PRT_CNG_LVL",
    "route_risk_level": "RT_RSK_IDX",
}

# Keeping all the columns we mapped for this demo and rename them
df_leagacy = df[list(legacy_mapping.keys())].rename(columns=legacy_mapping)

# Add a fake ingestion flag to make it look like an automated legacy system.
df_leagacy["SYS_INGEST_FLAG"] = "Y"

# Connect to the Docker MSSQL SERVER ->
print("Connecting to the legacy MSSQL database.")

# use the pyodbc driver. Ensure that you have ODBC driver 17 or 18.
connection_string = (
    f"DRIVER={{ODBC Driver 18 for SQL SERVER}};"
    f"SERVER = {db_host}{db_port};"
    f"DATABASE=ColdChain;"
    f"UID={db_user};"
    "TrustServerCertificate=yes;"
)


params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={db_host},{db_port};"
    f"DATABASE={db_name};"
    f"UID={db_user};"
    f"PWD={db_password};"
    "TrustServerCertificate=yes;"
)

engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
# Ingest data into the messy table name ->
table_name = "TBL_SC_FLEET_HIST_RAW"
print(f"Ingesting into {table_name}.This may take a minute......")
df_leagacy.to_sql(table_name, engine, if_exists="replace", index=False, schema="dbo")

print("Legacy data ingestion completed.")
