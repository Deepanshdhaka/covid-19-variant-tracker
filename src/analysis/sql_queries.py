# File: src/analysis/sql_queries.py
"""
SQL schema and queries for COVID-19 variant data analysis.
Demonstrates how to structure and query the data using SQL.
"""

import sqlite3
from typing import List, Dict, Any
import os


# SQL Schema Definition
COVID_SCHEMA = """
CREATE TABLE IF NOT EXISTS covid_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL,
    region VARCHAR(100) NOT NULL,
    variant VARCHAR(50) NOT NULL,
    cases INTEGER NOT NULL,
    deaths INTEGER NOT NULL,
    vaccinations INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_date ON covid_data(date);
CREATE INDEX IF NOT EXISTS idx_region ON covid_data(region);
CREATE INDEX IF NOT EXISTS idx_variant ON covid_data(variant);
CREATE INDEX IF NOT EXISTS idx_region_variant ON covid_data(region, variant);
"""


def create_database(db_path: str) -> None:
    """
    Create SQLite database with COVID-19 schema.
    
    Args:
        db_path: Path to database file
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.executescript(COVID_SCHEMA)
    conn.commit()
    conn.close()
    print(f"Database created at {db_path}")


def insert_records(db_path: str, records: List[Dict[str, Any]]) -> None:
    """
    Insert COVID-19 records into database.
    
    Args:
        db_path: Path to database file
        records: List of COVID-19 records
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    for record in records:
        cursor.execute("""
            INSERT INTO covid_data (date, region, variant, cases, deaths, vaccinations)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            record['date'].strftime('%Y-%m-%d') if hasattr(record['date'], 'strftime') else record['date'],
            record['region'],
            record['variant'],
            record['cases'],
            record['deaths'],
            record['vaccinations']
        ))
    
    conn.commit()
    conn.close()
    print(f"Inserted {len(records)} records")


# Complex SQL Queries

QUERY_1_DOMINANT_VARIANT_BY_REGION = """
-- Query 1: Most dominant variant by region
SELECT 
    region,
    variant,
    SUM(cases) as total_cases
FROM covid_data
GROUP BY region, variant
HAVING SUM(cases) = (
    SELECT MAX(total)
    FROM (
        SELECT SUM(cases) as total
        FROM covid_data c2
        WHERE c2.region = covid_data.region
        GROUP BY c2.variant
    )
)
ORDER BY total_cases DESC;
"""

QUERY_2_GROWTH_TRENDS = """
-- Query 2: Weekly growth trends by variant
SELECT 
    variant,
    strftime('%Y-W%W', date) as week,
    SUM(cases) as weekly_cases,
    SUM(deaths) as weekly_deaths,
    ROUND(SUM(deaths) * 100.0 / NULLIF(SUM(cases), 0), 2) as mortality_rate
FROM covid_data
GROUP BY variant, week
ORDER BY week DESC, weekly_cases DESC
LIMIT 50;
"""

QUERY_3_MORTALITY_BY_VARIANT = """
-- Query 3: Mortality rate by variant
SELECT 
    variant,
    SUM(cases) as total_cases,
    SUM(deaths) as total_deaths,
    ROUND(SUM(deaths) * 100.0 / NULLIF(SUM(cases), 0), 2) as case_fatality_rate,
    COUNT(DISTINCT region) as regions_affected
FROM covid_data
GROUP BY variant
ORDER BY case_fatality_rate DESC;
"""

QUERY_4_VACCINATION_IMPACT = """
-- Query 4: Vaccination impact analysis
SELECT 
    region,
    SUM(vaccinations) as total_vaccinations,
    SUM(cases) as total_cases,
    SUM(deaths) as total_deaths,
    ROUND(SUM(vaccinations) * 1.0 / NULLIF(SUM(cases), 0), 2) as vaccinations_per_case,
    ROUND(SUM(deaths) * 100.0 / NULLIF(SUM(cases), 0), 2) as mortality_rate
FROM covid_data
GROUP BY region
ORDER BY vaccinations_per_case DESC;
"""

QUERY_5_TOP_AFFECTED_REGIONS = """
-- Query 5: Top 10 most affected regions
SELECT 
    region,
    COUNT(*) as record_count,
    SUM(cases) as total_cases,
    SUM(deaths) as total_deaths,
    SUM(vaccinations) as total_vaccinations,
    ROUND(AVG(cases), 0) as avg_daily_cases,
    ROUND(SUM(deaths) * 100.0 / NULLIF(SUM(cases), 0), 2) as mortality_rate
FROM covid_data
GROUP BY region
ORDER BY total_cases DESC
LIMIT 10;
"""

QUERY_6_VARIANT_PREVALENCE = """
-- Query 6: Variant prevalence over time
SELECT 
    strftime('%Y-%m', date) as month,
    variant,
    SUM(cases) as monthly_cases,
    ROUND(
        SUM(cases) * 100.0 / (
            SELECT SUM(cases)
            FROM covid_data c2
            WHERE strftime('%Y-%m', c2.date) = strftime('%Y-%m', covid_data.date)
        ), 2
    ) as prevalence_percentage
FROM covid_data
GROUP BY month, variant
ORDER BY month DESC, monthly_cases DESC;
"""

QUERY_7_EMERGING_VARIANTS = """
-- Query 7: Emerging variants (high recent growth)
WITH recent_data AS (
    SELECT variant, SUM(cases) as recent_cases
    FROM covid_data
    WHERE date >= date('now', '-30 days')
    GROUP BY variant
),
historical_data AS (
    SELECT variant, SUM(cases) as historical_cases
    FROM covid_data
    WHERE date < date('now', '-30 days')
    GROUP BY variant
)
SELECT 
    r.variant,
    r.recent_cases,
    COALESCE(h.historical_cases, 0) as historical_cases,
    ROUND(
        (r.recent_cases - COALESCE(h.historical_cases, 0)) * 100.0 / 
        NULLIF(COALESCE(h.historical_cases, 1), 0), 
        2
    ) as growth_rate
FROM recent_data r
LEFT JOIN historical_data h ON r.variant = h.variant
ORDER BY growth_rate DESC;
"""


def execute_query(db_path: str, query: str) -> List[tuple]:
    """
    Execute a SQL query and return results.
    
    Args:
        db_path: Path to database file
        query: SQL query string
        
    Returns:
        List of result tuples
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    return results


def execute_all_queries(db_path: str) -> Dict[str, List[tuple]]:
    """
    Execute all predefined queries.
    
    Args:
        db_path: Path to database file
        
    Returns:
        Dictionary mapping query name to results
    """
    queries = {
        'Dominant Variant by Region': QUERY_1_DOMINANT_VARIANT_BY_REGION,
        'Weekly Growth Trends': QUERY_2_GROWTH_TRENDS,
        'Mortality by Variant': QUERY_3_MORTALITY_BY_VARIANT,
        'Vaccination Impact': QUERY_4_VACCINATION_IMPACT,
        'Top Affected Regions': QUERY_5_TOP_AFFECTED_REGIONS,
        'Variant Prevalence': QUERY_6_VARIANT_PREVALENCE,
        'Emerging Variants': QUERY_7_EMERGING_VARIANTS
    }
    
    results = {}
    for name, query in queries.items():
        results[name] = execute_query(db_path, query)
    
    return results


# Example usage
if __name__ == "__main__":
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    from data_processing.data_loader import load_covid_data
    from data_processing.data_transformations import convert_records_to_typed
    
    # Setup database
    db_path = "../../data/covid_variants.db"
    os.makedirs("../../data", exist_ok=True)
    
    create_database(db_path)
    
    # Load and insert data
    csv_path = "../../data/covid_variants.csv"
    raw_data = load_covid_data(csv_path)
    typed_data = convert_records_to_typed(raw_data)
    
    insert_records(db_path, typed_data)
    
    # Execute queries
    print("\n=== Executing SQL Queries ===\n")
    
    all_results = execute_all_queries(db_path)
    
    for query_name, results in all_results.items():
        print(f"=== {query_name} ===")
        for row in results[:5]:  # Show first 5 results
            print(row)
        print()