

import pandas as pd
import mysql.connector
from mysql.connector import Error
import os

MYSQL_PASSWORD = "yourpassword"      

DATA_FOLDER = r"C:\StartupProject\data"   

#  CONNECT TO MYSQL

print("Connecting to MySQL...")
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password=MYSQL_PASSWORD,
        database="startup_analytics"
    )
    cursor = conn.cursor()
    print("✓ Connected to MySQL successfully!\n")
except Error as e:
    print(f"✗ Connection failed: {e}")
    print("Check your password and make sure MySQL is running.")
    exit()


#  HELPER FUNCTION — Insert a DataFrame into MySQL

def insert_dataframe(df, table_name, cursor, conn):
    """Insert all rows of a DataFrame into a MySQL table."""
    if df.empty:
        print(f"  ✗ No data to insert for {table_name}")
        return

    # Replace NaN with None (MySQL understands None as NULL)
    df = df.where(pd.notnull(df), None)

    cols = ", ".join(df.columns)
    placeholders = ", ".join(["%s"] * len(df.columns))
    sql = f"INSERT IGNORE INTO {table_name} ({cols}) VALUES ({placeholders})"

    rows = [tuple(row) for row in df.itertuples(index=False, name=None)]

    try:
        cursor.executemany(sql, rows)
        conn.commit()
        print(f"  ✓ Inserted {cursor.rowcount} rows into {table_name}")
    except Error as e:
        conn.rollback()
        print(f"  ✗ Error inserting into {table_name}: {e}")


#   DROP & RECREATE TABLES 


print("Creating tables in MySQL...")

cursor.execute("DROP TABLE IF EXISTS investments")
cursor.execute("DROP TABLE IF EXISTS acquisitions")
cursor.execute("DROP TABLE IF EXISTS ipos")
cursor.execute("DROP TABLE IF EXISTS funding_rounds")
cursor.execute("DROP TABLE IF EXISTS objects")

cursor.execute("""
CREATE TABLE objects (
    id                VARCHAR(50) PRIMARY KEY,
    entity_type       VARCHAR(50),
    name              VARCHAR(500),
    category_code     VARCHAR(100),
    status            VARCHAR(50),
    founded_at        DATE,
    closed_at         DATE,
    country_code      CHAR(5),
    state_code        VARCHAR(20),
    city              VARCHAR(200),
    region            VARCHAR(200),
    first_funding_at  DATE,
    last_funding_at   DATE,
    funding_rounds    INT,
    funding_total_usd DECIMAL(20,2)
)
""")

cursor.execute("""
CREATE TABLE funding_rounds (
    id                  INT PRIMARY KEY,
    object_id           VARCHAR(50),
    funded_at           DATE,
    funding_round_type  VARCHAR(100),
    funding_round_code  VARCHAR(50),
    raised_amount_usd   DECIMAL(20,2)
)
""")

cursor.execute("""
CREATE TABLE acquisitions (
    id                   INT PRIMARY KEY,
    acquiring_object_id  VARCHAR(50),
    acquired_object_id   VARCHAR(50),
    term_code            VARCHAR(50),
    price_amount         DECIMAL(20,2),
    price_currency_code  VARCHAR(10),
    acquired_at          DATE
)
""")

cursor.execute("""
CREATE TABLE ipos (
    id                      INT PRIMARY KEY,
    object_id               VARCHAR(50),
    valuation_amount        DECIMAL(20,2),
    valuation_currency_code VARCHAR(10),
    raised_amount           DECIMAL(20,2),
    public_at               DATE,
    stock_symbol            VARCHAR(20)
)
""")

cursor.execute("""
CREATE TABLE investments (
    id                  INT PRIMARY KEY,
    funding_round_id    INT,
    funded_object_id    VARCHAR(50),
    investor_object_id  VARCHAR(50)
)
""")

conn.commit()
print("✓ All tables created!\n")

#  IMPORT objects.csv  (companies + investors)


print("=" * 50)
print("Importing objects.csv (this will take a few minutes)...")
print("=" * 50)

objects_path = os.path.join(DATA_FOLDER, "objects.csv")


objects_cols = [
    'id', 'entity_type', 'name', 'category_code', 'status',
    'founded_at', 'closed_at', 'country_code', 'state_code',
    'city', 'region', 'first_funding_at', 'last_funding_at',
    'funding_rounds', 'funding_total_usd'
]

# Read in chunks because the file is 1.2 million rows
chunk_size = 10000
total_rows = 0
chunk_num  = 0

for chunk in pd.read_csv(
    objects_path,
    usecols=objects_cols,          # only read columns we need
    chunksize=chunk_size,
    low_memory=False,
    on_bad_lines='skip',           # skip any broken rows
    encoding='utf-8',
    encoding_errors='replace'
):
    chunk_num += 1

    # Clean date columns
    for date_col in ['founded_at', 'closed_at', 'first_funding_at', 'last_funding_at']:
        chunk[date_col] = pd.to_datetime(chunk[date_col], errors='coerce').dt.date

    # Clean numeric columns
    chunk['funding_total_usd'] = pd.to_numeric(chunk['funding_total_usd'], errors='coerce')
    chunk['funding_rounds']    = pd.to_numeric(chunk['funding_rounds'],    errors='coerce')

    insert_dataframe(chunk, 'objects', cursor, conn)
    total_rows += len(chunk)
    print(f"  Progress: {total_rows:,} rows processed...")

print(f"✓ objects.csv done! Total: {total_rows:,} rows\n")


#  IMPORT funding_rounds.csv


print("Importing funding_rounds.csv...")

fr_path = os.path.join(DATA_FOLDER, "funding_rounds.csv")
fr_cols = ['id', 'object_id', 'funded_at', 'funding_round_type',
           'funding_round_code', 'raised_amount_usd']

df_fr = pd.read_csv(fr_path, usecols=fr_cols, low_memory=False,
                    on_bad_lines='skip', encoding_errors='replace')

df_fr['funded_at']        = pd.to_datetime(df_fr['funded_at'], errors='coerce').dt.date
df_fr['raised_amount_usd']= pd.to_numeric(df_fr['raised_amount_usd'], errors='coerce')
df_fr['id']               = pd.to_numeric(df_fr['id'], errors='coerce')
df_fr = df_fr.dropna(subset=['id'])
df_fr['id'] = df_fr['id'].astype(int)

insert_dataframe(df_fr, 'funding_rounds', cursor, conn)
print()


#  IMPORT acquisitions.csv

print("Importing acquisitions.csv...")

acq_path = os.path.join(DATA_FOLDER, "acquisitions.csv")
acq_cols = ['id', 'acquiring_object_id', 'acquired_object_id',
            'term_code', 'price_amount', 'price_currency_code', 'acquired_at']

df_acq = pd.read_csv(acq_path, usecols=acq_cols, low_memory=False,
                     on_bad_lines='skip', encoding_errors='replace')

df_acq['acquired_at']  = pd.to_datetime(df_acq['acquired_at'], errors='coerce').dt.date
df_acq['price_amount'] = pd.to_numeric(df_acq['price_amount'], errors='coerce')
df_acq['id']           = pd.to_numeric(df_acq['id'], errors='coerce')
df_acq = df_acq.dropna(subset=['id'])
df_acq['id'] = df_acq['id'].astype(int)

insert_dataframe(df_acq, 'acquisitions', cursor, conn)
print()


# IMPORT ipos.csv


print("Importing ipos.csv...")

ipo_path = os.path.join(DATA_FOLDER, "ipos.csv")
ipo_cols = ['id', 'object_id', 'valuation_amount', 'valuation_currency_code',
            'raised_amount', 'public_at', 'stock_symbol']

df_ipo = pd.read_csv(ipo_path, usecols=ipo_cols, low_memory=False,
                     on_bad_lines='skip', encoding_errors='replace')

df_ipo['public_at']         = pd.to_datetime(df_ipo['public_at'], errors='coerce').dt.date
df_ipo['valuation_amount']  = pd.to_numeric(df_ipo['valuation_amount'], errors='coerce')
df_ipo['raised_amount']     = pd.to_numeric(df_ipo['raised_amount'],    errors='coerce')
df_ipo['id']                = pd.to_numeric(df_ipo['id'], errors='coerce')
df_ipo = df_ipo.dropna(subset=['id'])
df_ipo['id'] = df_ipo['id'].astype(int)

insert_dataframe(df_ipo, 'ipos', cursor, conn)
print()


# IMPORT investments.csv

print("Importing investments.csv...")

inv_path = os.path.join(DATA_FOLDER, "investments.csv")
inv_cols = ['id', 'funding_round_id', 'funded_object_id', 'investor_object_id']

df_inv = pd.read_csv(inv_path, usecols=inv_cols, low_memory=False,
                     on_bad_lines='skip', encoding_errors='replace')

df_inv['id']              = pd.to_numeric(df_inv['id'],              errors='coerce')
df_inv['funding_round_id']= pd.to_numeric(df_inv['funding_round_id'],errors='coerce')
df_inv = df_inv.dropna(subset=['id'])
df_inv['id']               = df_inv['id'].astype(int)
df_inv['funding_round_id'] = df_inv['funding_round_id'].astype(int)

insert_dataframe(df_inv, 'investments', cursor, conn)
print()


#  DONE — Show summary

print("=" * 50)
print("ALL IMPORTS COMPLETE! Here's what's in your database:")
print("=" * 50)

for table in ['objects', 'funding_rounds', 'acquisitions', 'ipos', 'investments']:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"  {table:<20} → {count:>10,} rows")

cursor.close()
conn.close()
print("\n✓ MySQL connection closed.")
print("\nNext step: Run the analysis queries in MySQL Workbench!")