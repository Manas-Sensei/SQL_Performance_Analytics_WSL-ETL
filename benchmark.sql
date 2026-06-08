-- ====================================================================
-- SQL PERFORMANCE & ANALYTICS WORKLOAD BENCHMARKS
-- Project: WSL-ETL 1,000,000 Row Case Study
-- ====================================================================

-- Activate native database stopwatch tracking
-- \timing on

-- --------------------------------------------------------------------
-- TEST 1: B-TREE INDEXING PERFORMANCE
-- --------------------------------------------------------------------
-- Unoptimized (Full Table Scan):
SELECT * FROM transactions WHERE user_id = 45291;

-- Optimized (B-Tree Index Scan):
CREATE INDEX idx_transactions_user_id ON transactions(user_id);
SELECT * FROM transactions WHERE user_id = 45291;


-- --------------------------------------------------------------------
-- TEST 2: RELATIONAL JOINS
-- --------------------------------------------------------------------
-- Unoptimized (Implicit Cartesian Product):
SELECT * FROM transactions, users WHERE transactions.user_id = users.user_id;

-- Optimized (Explicit INNER JOIN):
SELECT * FROM transactions 
INNER JOIN users ON transactions.user_id = users.user_id;


-- --------------------------------------------------------------------
-- TEST 3: TABLE PARTITIONING & PRUNING
-- --------------------------------------------------------------------
-- Unoptimized (Scanning single massive heap):
SELECT COUNT(*) FROM transactions_raw WHERE user_id BETWEEN 1 AND 250000;

-- Optimized (Partition Pruning - scanning 1 of 4 physical shards):
SELECT COUNT(*) FROM transactions_partitioned WHERE user_id BETWEEN 1 AND 250000;


-- --------------------------------------------------------------------
-- TEST 4: STRING VS MATH LOGIC
-- --------------------------------------------------------------------
-- Unoptimized (Runtime Text Casting & Wildcard matching):
SELECT SUM(amount) FROM transactions WHERE user_id::text LIKE '500%';

-- Optimized (Raw CPU Register Integer Math):
SELECT SUM(amount) FROM transactions WHERE user_id BETWEEN 500000 AND 500999;


-- --------------------------------------------------------------------
-- TEST 5: QUERY PROJECTIONS
-- --------------------------------------------------------------------
-- Unoptimized (Unnecessary Disk/Memory I/O overhead):
SELECT * FROM transactions WHERE user_id = 78210;

-- Optimized (Covering Index Scan via Named Selection):
SELECT transaction_id, amount FROM transactions WHERE user_id = 78210;
