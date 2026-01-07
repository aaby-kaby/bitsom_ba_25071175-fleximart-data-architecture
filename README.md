# FlexiMart Data Architecture Project

**Student Name:** Aabha Kabra
**Student ID:** bitsom_ba_25071175
**Email:** [Your Email]
**Date:** 2024-01-07

## Project Overview

This project implements a comprehensive data architecture for FlexiMart, an e-commerce company. It includes an ETL pipeline to clean and load raw data into a PostgreSQL database, a NoSQL analysis and implementation using MongoDB for a diverse product catalog, and a Data Warehouse design with a Star Schema for analytical reporting.

## Repository Structure

```
.
├── data/                               # Input data files
│   ├── customers_raw.csv
│   ├── products_raw.csv
│   └── sales_raw.csv
├── part1-database-etl/
│   ├── etl_pipeline.py                 # Python script for ETL
│   ├── schema_documentation.md         # Database schema docs
│   ├── business_queries.sql            # SQL for business questions
│   └── data_quality_report.txt         # Generated report
├── part2-nosql/
│   ├── nosql_analysis.md               # Analysis of NoSQL vs RDBMS
│   ├── mongodb_operations.js           # MongoDB operations script
│   └── products_catalog.json           # Sample JSON data
├── part3-datawarehouse/
│   ├── star_schema_design.md           # Data Warehouse design docs
│   ├── warehouse_schema.sql            # Schema creation SQL
│   ├── warehouse_data.sql              # Data insertion SQL
│   └── analytics_queries.sql           # OLAP queries
├── run_sql.py                          # Helper script to execute SQL files
└── README.md                           # Project documentation
```

## Technologies Used

- **Python 3.x**: For ETL scripting (`pandas`, `psycopg2`, `sqlalchemy`).
- **PostgreSQL**: For the relational database and data warehouse (hosted on Neon).
- **MongoDB**: For the product catalog (hosted on Atlas).

## Setup Instructions

### Prerequisites
- Python 3 installed.
- PostgreSQL and MongoDB access.

### Installation
1.  Create a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate
    pip install pandas psycopg2-binary sqlalchemy
    ```

### Running the Project

#### Part 1: ETL Pipeline
Run the ETL script to clean data and load it into PostgreSQL:
```bash
python part1-database-etl/etl_pipeline.py
```
This will generate `part1-database-etl/data_quality_report.txt`.

Run business queries:
```bash
python run_sql.py part1-database-etl/business_queries.sql
```
(Results are also saved in `part1-database-etl/business_queries_results.txt` for reference)

#### Part 2: NoSQL Operations
Run the MongoDB operations script:
```bash
mongosh "[Your MongoDB Connection String]" -f part2-nosql/mongodb_operations.js
```
(Results are also saved in `part2-nosql/mongodb_results.txt` for reference)

#### Part 3: Data Warehouse
Setup the warehouse schema and load data:
```bash
python run_sql.py part3-datawarehouse/warehouse_schema.sql
python run_sql.py part3-datawarehouse/warehouse_data.sql
```

Run analytical queries:
```bash
python run_sql.py part3-datawarehouse/analytics_queries.sql
```
(Results are also saved in `part3-datawarehouse/analytics_queries_results.txt` for reference)

## Key Learnings

- **ETL Complexity**: Handling dirty data requires careful cleaning strategies (deduplication, standardization) before loading into a strict schema.
- **NoSQL Flexibility**: MongoDB is excellent for hierarchical data like product reviews, avoiding complex joins.
- **Dimensional Modeling**: Designing a Star Schema with surrogate keys and appropriate granularity is crucial for flexible and performant analytics.

## Challenges Faced

1.  **Data Quality**: The raw CSVs had inconsistent formats (dates, phone numbers) which required robust regex and parsing logic in Python.
2.  **Environment Setup**: Managing database connections and dependencies in a restricted environment required setting up a virtual environment and using helper scripts.
