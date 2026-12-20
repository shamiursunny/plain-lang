# Roadmap (plans, not promises)
1. Native speed core for table steps (C++ or Rust) as an optional add-on with automatic fallback to the Python code, proven identical by the existing test suites.
2. Optional connectors: PostgreSQL, MySQL, SQL Server, Snowflake, BigQuery (separate packages so the core stays dependency-free).
3. Parquet and Arrow files (optional).
4. Parallel processing of independent pieces.
5. Right and outer joins, window functions, multi-sheet Excel.
6. A plugin system for your own functions.
7. External security review and signed, reproducible releases.
