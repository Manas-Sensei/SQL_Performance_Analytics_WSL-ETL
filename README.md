# SQL Performance & Analytics (WSL-ETL)

This project is a personal case study I built to test and prove how database design choices directly impact query speeds and system resources. Working with a local PostgreSQL instance inside WSL (Windows Subsystem for Linux), I engineered a pipeline that handles 1,000,000 records and ran targeted benchmark tests to watch how the database engine executes under the hood.

The goal wasn't just to make queries that "work," but to mathematically prove how much faster a production-ready database runs compared to a raw, unoptimized setup.

---

## 🏗️ The System & Data Setup

I treated this pipeline exactly like a real-world production task, using a single, flat data file as the source of truth to maintain strict data integrity without any runtime random generations during the ingest phase.

1. **The Raw Dataset (`data_generate.py`):** A Python script uses Pandas and NumPy to generate a heavy, 1,000,000-row flat file (`transactions.csv`) containing transaction IDs, user IDs, amounts spent, categorical fields, and user premium flags.
2. **The ETL & Warehouse Layer (`upgrade.py`):** This is the core pipeline. It reads the CSV file, normalizes the text data, extracts unique user keys to build a clean `users` dimension lookup table, and streams the entire dataset into a partitioned PostgreSQL table using high-speed in-memory buffer streams (`io.StringIO`).

### Architecture Standard
* **Fact Table:** `transactions_partitioned` (Physically split into 4 storage shards based on `user_id` boundaries).
* **Dimension Table:** `users` (Derived deterministically straight from the distinct operational records in the flat file).

---

## ⏱️ Live System Performance Scoreboard

To see the real-world difference, I turned on the native database stopwatch (`\timing on`) and ran 5 specific query tests. These are the exact execution times captured directly from my machine's hardware registers:

| Test Scenario | Unoptimized "Noob" Setup | Production "Pro" Setup | Real Speedup Impact | What Is Happening at the Hardware Level? |
| :--- | :--- | :--- | :--- | :--- |
| **1. B-Tree Indexing** | 25.123 ms | 2.006 ms | **🚀 92.0% Faster** | Replaced a brutal Full Table Scan (reading every single row) with a lightning-fast B-Tree Index tree search. |
| **2. Relational Joins** | 3.552 ms | 2.067 ms | **🚀 41.8% Faster** | Switched from an implicit comma Cartesian product to an explicit `INNER JOIN`, allowing the engine to stream records efficiently. |
| **3. Table Partitioning** | 147.772 ms | 27.009 ms | **🚀 81.7% Faster** | Triggered **Partition Pruning**. The query planner read the constraints, instantly skipped 3 unrelated physical disk shards, and scanned only 1 shard. |
| **4. String vs Math Logic** | 111.446 ms | 4.357 ms | **🚀 96.1% Faster** | Dropped heavy runtime text casting (`::text LIKE`) for raw integer range math, executing directly inside CPU registers. |
| **5. Query Projections** | 1.820 ms | 1.582 ms | **🚀 13.1% Faster** | Replaced `SELECT *` with a tight, named selection. This triggered a **Covering Index Scan**, answering the query entirely out of lightweight index memory. |

---

## 🚀 How to Run and Test This Project Locally

If you want to spin up this project on your own machine, follow these steps sequentially:

### 1. Initialize Your Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install pandas numpy psycopg2-binary sqlalchemy
