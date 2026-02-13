# File: src/data_processing/data_transformations.py
"""
Functional data transformations for COVID-19 variant analysis.
All functions are pure and composable.
"""

from typing import List, Dict, Any, Callable
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.functional_helpers import (
    group_by, safe_divide, calculate_percentage, parse_date, format_date
)


def convert_to_typed_record(record: Dict[str, str]) -> Dict[str, Any]:
    """
    Convert string values to appropriate types.
    
    Args:
        record: Record with string values
        
    Returns:
        Record with typed values
    """
    return {
        'date': parse_date(record['date']),
        'region': record['region'],
        'variant': record['variant'],
        'cases': int(record['cases']),
        'deaths': int(record['deaths']),
        'vaccinations': int(record['vaccinations'])
    }


def convert_records_to_typed(records: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    """
    Convert all records to typed format.
    
    Args:
        records: List of records with string values
        
    Returns:
        List of records with typed values
    """
    return list(map(convert_to_typed_record, records))


def calculate_mortality_rate(record: Dict[str, Any]) -> float:
    """
    Calculate mortality rate for a record.
    
    Args:
        record: COVID-19 record
        
    Returns:
        Mortality rate as percentage
    """
    return calculate_percentage(record['deaths'], record['cases'])


def add_mortality_rate(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Add mortality rate to record (pure function - returns new dict).
    
    Args:
        record: COVID-19 record
        
    Returns:
        New record with mortality_rate field
    """
    return {
        **record,
        'mortality_rate': calculate_mortality_rate(record)
    }


def enrich_records_with_metrics(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Add calculated metrics to all records.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        List of enriched records
    """
    return list(map(add_mortality_rate, records))


def aggregate_by_region(records: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Aggregate data by region.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        Dictionary mapping region to aggregated stats
    """
    grouped = group_by(lambda r: r['region'], records)
    
    result = {}
    for region, region_records in grouped.items():
        total_cases = sum(r['cases'] for r in region_records)
        total_deaths = sum(r['deaths'] for r in region_records)
        total_vaccinations = sum(r['vaccinations'] for r in region_records)
        
        result[region] = {
            'region': region,
            'total_cases': total_cases,
            'total_deaths': total_deaths,
            'total_vaccinations': total_vaccinations,
            'mortality_rate': calculate_percentage(total_deaths, total_cases),
            'record_count': len(region_records)
        }
    
    return result


def aggregate_by_variant(records: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Aggregate data by variant.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        Dictionary mapping variant to aggregated stats
    """
    grouped = group_by(lambda r: r['variant'], records)
    
    result = {}
    for variant, variant_records in grouped.items():
        total_cases = sum(r['cases'] for r in variant_records)
        total_deaths = sum(r['deaths'] for r in variant_records)
        
        result[variant] = {
            'variant': variant,
            'total_cases': total_cases,
            'total_deaths': total_deaths,
            'mortality_rate': calculate_percentage(total_deaths, total_cases),
            'record_count': len(variant_records)
        }
    
    return result


def aggregate_by_region_and_variant(
    records: List[Dict[str, Any]]
) -> Dict[str, Dict[str, Dict[str, Any]]]:
    """
    Aggregate data by both region and variant.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        Nested dictionary: region -> variant -> stats
    """
    # First group by region
    by_region = group_by(lambda r: r['region'], records)
    
    result = {}
    for region, region_records in by_region.items():
        # Then group each region by variant
        by_variant = aggregate_by_variant(region_records)
        result[region] = by_variant
    
    return result


def calculate_daily_growth_rate(sorted_records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Calculate day-over-day growth rate for sorted time series data.
    Records must be sorted by date.
    
    Args:
        sorted_records: List of records sorted by date
        
    Returns:
        List of records with growth_rate field added
    """
    if len(sorted_records) < 2:
        return sorted_records
    
    result = []
    
    for i, record in enumerate(sorted_records):
        if i == 0:
            # First record has no previous day
            enriched = {**record, 'growth_rate': 0.0}
        else:
            prev_cases = sorted_records[i - 1]['cases']
            curr_cases = record['cases']
            
            # Calculate percentage change
            if prev_cases > 0:
                growth_rate = ((curr_cases - prev_cases) / prev_cases) * 100
            else:
                growth_rate = 0.0 if curr_cases == 0 else 100.0
            
            enriched = {**record, 'growth_rate': growth_rate}
        
        result.append(enriched)
    
    return result


def sort_by_date(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Sort records by date.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        Sorted list of records
    """
    return sorted(records, key=lambda r: r['date'])


def filter_by_date_range(
    records: List[Dict[str, Any]],
    start_date: datetime,
    end_date: datetime
) -> List[Dict[str, Any]]:
    """
    Filter records within a date range.
    
    Args:
        records: List of COVID-19 records
        start_date: Start date (inclusive)
        end_date: End date (inclusive)
        
    Returns:
        Filtered list of records
    """
    return [
        r for r in records 
        if start_date <= r['date'] <= end_date
    ]


def filter_by_region(records: List[Dict[str, Any]], region: str) -> List[Dict[str, Any]]:
    """
    Filter records by region.
    
    Args:
        records: List of COVID-19 records
        region: Region name
        
    Returns:
        Filtered list of records
    """
    return [r for r in records if r['region'] == region]


def filter_by_variant(records: List[Dict[str, Any]], variant: str) -> List[Dict[str, Any]]:
    """
    Filter records by variant.
    
    Args:
        records: List of COVID-19 records
        variant: Variant name
        
    Returns:
        Filtered list of records
    """
    return [r for r in records if r['variant'] == variant]


def calculate_variant_prevalence(
    records: List[Dict[str, Any]]
) -> Dict[str, float]:
    """
    Calculate prevalence of each variant as percentage of total cases.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        Dictionary mapping variant to prevalence percentage
    """
    total_cases = sum(r['cases'] for r in records)
    variant_stats = aggregate_by_variant(records)
    
    return {
        variant: calculate_percentage(stats['total_cases'], total_cases)
        for variant, stats in variant_stats.items()
    }


def get_top_n_by_cases(
    aggregated_data: Dict[str, Dict[str, Any]],
    n: int
) -> List[Dict[str, Any]]:
    """
    Get top N entries by total cases.
    
    Args:
        aggregated_data: Dictionary of aggregated statistics
        n: Number of top entries to return
        
    Returns:
        List of top N entries sorted by cases
    """
    sorted_data = sorted(
        aggregated_data.values(),
        key=lambda x: x['total_cases'],
        reverse=True
    )
    return sorted_data[:n]


# Example usage
if __name__ == "__main__":
    from data_loader import load_covid_data
    
    # Load data
    data_path = "../../data/covid_variants.csv"
    raw_data = load_covid_data(data_path)
    
    print("\n=== Data Transformation Examples ===")
    
    # Convert to typed records
    typed_data = convert_records_to_typed(raw_data[:100])
    print(f"\nConverted {len(typed_data)} records to typed format")
    print(f"Sample: {typed_data[0]}")
    
    # Enrich with metrics
    enriched_data = enrich_records_with_metrics(typed_data)
    print(f"\nEnriched with mortality rates")
    print(f"Sample mortality rate: {enriched_data[0]['mortality_rate']:.2f}%")
    
    # Aggregate by region
    by_region = aggregate_by_region(enriched_data)
    print(f"\n=== Aggregation by Region ===")
    for region, stats in list(by_region.items())[:3]:
        print(f"{region}: {stats['total_cases']} cases, "
              f"{stats['mortality_rate']:.2f}% mortality")
    
    # Aggregate by variant
    by_variant = aggregate_by_variant(enriched_data)
    print(f"\n=== Aggregation by Variant ===")
    for variant, stats in list(by_variant.items())[:3]:
        print(f"{variant}: {stats['total_cases']} cases, "
              f"{stats['mortality_rate']:.2f}% mortality")
    
    # Calculate prevalence
    prevalence = calculate_variant_prevalence(enriched_data)
    print(f"\n=== Variant Prevalence ===")
    for variant, pct in prevalence.items():
        print(f"{variant}: {pct:.2f}%")