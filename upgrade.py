# =====================================================================
# AUTHOR: ManasSensei
# STEP 2: Loading data cleanly into PostgreSQL tables
# =====================================================================

import pandas as pd
import numpy as np
import psycopg2
from sqlalchemy import create_engine
import io
import os

print(">>> Checking if the raw CSV file exists in our folder...")

if not os.path.exists('transactions.csv'):
    raise FileNotFoundError(">>> Error: 'transactions.csv' is missing! Please run the data_generate.py script first.")

print(">>> Reading the CSV file to extract real source data...")
csv_source = pd.read_csv('transactions.csv')

#Database Connection...
print(">>> Connecting to the local PostgreSQL database server...")

db_connection_string = 'postgresql+psycopg2://manassensei:Password%400075@localhost/dev_warehouse'
engine = create_engine(db_connection_string)

raw_conn = psycopg2.connect(
    dbname="dev_warehouse",
    user="manassensei",
    password="Password@0075",
    host="localhost"
)
db_cursor = raw_conn.cursor()
raw_conn.autocommit = False

#Dimension TABLE
print(">>> Extracting unique users and their premium status directly from the CSV...")
users_df = csv_source[['User_ID', 'Is_Premium_User']].drop_duplicates(subset=['User_ID']).copy()
users_df.columns = ['user_id', 'is_premium_user']
print(">>> Creating the users lookup table in PostgreSQL...")
users_df.to_sql('users', engine, if_exists='replace', index=False)

#Partition Fact TABLE
print(">>> Making the master partitioned transactions table...")
db_cursor.execute("DROP TABLE IF EXISTS transactions_partitioned CASCADE;")
db_cursor.execute("""
CREATE TABLE transactions_partitioned (
    transaction_id INT,
    user_id INT,
    amount_spent NUMERIC,
    category_id INT
) PARTITION BY RANGE (user_id);
""")

print(">>> Creating the 4 physical partition blocks on the disk...")
db_cursor.execute("CREATE TABLE trans_part_1 PARTITION OF transactions_partitioned FOR VALUES FROM (10000) TO (30000);")
db_cursor.execute("CREATE TABLE trans_part_2 PARTITION OF transactions_partitioned FOR VALUES FROM (30000) TO (50000);")
db_cursor.execute("CREATE TABLE trans_part_3 PARTITION OF transactions_partitioned FOR VALUES FROM (50000) TO (70000);")
db_cursor.execute("CREATE TABLE trans_part_4 PARTITION OF transactions_partitioned FOR VALUES FROM (70000) TO (90000);")

#Transform...
print(">>> Mapping product categories to numeric IDs directly from the source string labels...")
category_mapping = {
    'Electronics': 1,
    'Clothing': 2,
    'Home': 3,
    'Books': 4,
    'Furniture': 5
}

fact_table_df = pd.DataFrame({
    'transaction_id': csv_source['Transaction_ID'],
    'user_id': csv_source['User_ID'],
    'amount_spent': csv_source['Amount_Spent'],
    'category_id': csv_source['Product_Category'].map(category_mapping)
})

#Loading(BULK INSERTING)...
print(">>> Bulk-streaming all 1,000,000 rows directly into PostgreSQL using memory streams...")
string_buffer = io.StringIO()
fact_table_df.to_csv(string_buffer, sep='\t', header=False, index=False)
string_buffer.seek(0)
db_cursor.copy_from(string_buffer, 'transactions_partitioned', sep='\t')

raw_conn.commit()
db_cursor.close()
raw_conn.close()
print(">>> [SUCCESS] The database is fully loaded, split, and ready for optimization tests!")
