# File: src/analysis/variant_analysis.py
"""
COVID-19 variant analysis functions.
Implements analytical functions for variant tracking and insights.
"""

from typing import List, Dict, Any, Tuple
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.functional_helpers import safe_divide, calculate_percentage
from data_processing.data_transformations import (
    group_by, sort_by_date, aggregate_by_region, aggregate_by_variant,
    calculate_variant_prevalence
)


def find_dominant_variant_by_region(
    records: List[Dict[str, Any]]
) -> Dict[str, Tuple[str, int]]:
    """
    Find the dominant variant in each region.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        Dictionary mapping region to (variant, case_count)
    """
    # Group by region
    by_region = group_by(lambda r: r['region'], records)
    
    result = {}
    for region, region_records in by_region.items():
        # Aggregate by variant within this region
        variant_totals = {}
        for record in region_records:
            variant = record['variant']
            if variant not in variant_totals:
                variant_totals[variant] = 0
            variant_totals[variant] += record['cases']
        
        # Find max
        if variant_totals:
            dominant = max(variant_totals.items(), key=lambda x: x[1])
            result[region] = dominant
    
    return result


def calculate_weekly_trends(
    records: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Calculate weekly aggregated trends.
    
    Args:
        records: List of COVID-19 records sorted by date
        
    Returns:
        List of weekly aggregated records
    """
    if not records:
        return []
    
    # Sort by date first
    sorted_records = sort_by_date(records)
    
    # Group by week
    weekly_data = {}
    
    for record in sorted_records:
        # Get the start of the week (Monday)
        date = record['date']
        week_start = date - timedelta(days=date.weekday())
        week_key = week_start.strftime('%Y-%m-%d')
        
        if week_key not in weekly_data:
            weekly_data[week_key] = {
                'week_start': week_start,
                'cases': 0,
                'deaths': 0,
                'vaccinations': 0
            }
        
        weekly_data[week_key]['cases'] += record['cases']
        weekly_data[week_key]['deaths'] += record['deaths']
        weekly_data[week_key]['vaccinations'] += record['vaccinations']
    
    # Convert to list and sort
    result = sorted(weekly_data.values(), key=lambda x: x['week_start'])
    
    return result


def calculate_growth_rate(
    current_value: float,
    previous_value: float
) -> float:
    """
    Calculate growth rate between two values.
    
    Args:
        current_value: Current period value
        previous_value: Previous period value
        
    Returns:
        Growth rate as percentage
    """
    if previous_value == 0:
        return 0.0 if current_value == 0 else 100.0
    
    return ((current_value - previous_value) / previous_value) * 100


def analyze_vaccination_impact(
    records: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Analyze the correlation between vaccinations and cases/deaths.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        Dictionary with vaccination impact analysis
    """
    # Group by region to analyze
    by_region = group_by(lambda r: r['region'], records)
    
    regional_analysis = {}
    
    for region, region_records in by_region.items():
        total_vacc = sum(r['vaccinations'] for r in region_records)
        total_cases = sum(r['cases'] for r in region_records)
        total_deaths = sum(r['deaths'] for r in region_records)
        
        # Calculate vaccination rate per case
        vacc_per_case = safe_divide(total_vacc, total_cases, 0)
        
        regional_analysis[region] = {
            'total_vaccinations': total_vacc,
            'total_cases': total_cases,
            'total_deaths': total_deaths,
            'vaccinations_per_case': vacc_per_case,
            'mortality_rate': calculate_percentage(total_deaths, total_cases)
        }
    
    return regional_analysis


def identify_emerging_variants(
    records: List[Dict[str, Any]],
    threshold_days: int = 30
) -> List[Dict[str, Any]]:
    """
    Identify variants showing rapid growth in recent period.
    
    Args:
        records: List of COVID-19 records
        threshold_days: Number of recent days to analyze
        
    Returns:
        List of emerging variants with growth metrics
    """
    if not records:
        return []
    
    # Sort by date
    sorted_records = sort_by_date(records)
    
    # Get recent date range
    latest_date = sorted_records[-1]['date']
    cutoff_date = latest_date - timedelta(days=threshold_days)
    
    # Split into recent and historical
    recent = [r for r in sorted_records if r['date'] >= cutoff_date]
    historical = [r for r in sorted_records if r['date'] < cutoff_date]
    
    # Aggregate by variant for both periods
    recent_by_variant = {}
    for record in recent:
        variant = record['variant']
        if variant not in recent_by_variant:
            recent_by_variant[variant] = 0
        recent_by_variant[variant] += record['cases']
    
    historical_by_variant = {}
    for record in historical:
        variant = record['variant']
        if variant not in historical_by_variant:
            historical_by_variant[variant] = 0
        historical_by_variant[variant] += record['cases']
    
    # Calculate growth rates
    emerging = []
    for variant, recent_cases in recent_by_variant.items():
        historical_cases = historical_by_variant.get(variant, 0)
        
        # Calculate daily average
        recent_avg = recent_cases / threshold_days
        historical_avg = historical_cases / max(len(historical), 1) if historical else 0
        
        growth_rate = calculate_growth_rate(recent_avg, historical_avg)
        
        if growth_rate > 0:  # Only positive growth
            emerging.append({
                'variant': variant,
                'recent_cases': recent_cases,
                'historical_cases': historical_cases,
                'growth_rate': growth_rate,
                'recent_daily_avg': recent_avg,
                'historical_daily_avg': historical_avg
            })
    
    # Sort by growth rate
    emerging.sort(key=lambda x: x['growth_rate'], reverse=True)
    
    return emerging


def calculate_case_fatality_rate_by_variant(
    records: List[Dict[str, Any]]
) -> Dict[str, float]:
    """
    Calculate case fatality rate for each variant.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        Dictionary mapping variant to CFR percentage
    """
    by_variant = group_by(lambda r: r['variant'], records)
    
    cfr_by_variant = {}
    for variant, variant_records in by_variant.items():
        total_cases = sum(r['cases'] for r in variant_records)
        total_deaths = sum(r['deaths'] for r in variant_records)
        
        cfr = calculate_percentage(total_deaths, total_cases)
        cfr_by_variant[variant] = cfr
    
    return cfr_by_variant


def get_top_affected_regions(
    records: List[Dict[str, Any]],
    n: int = 10
) -> List[Dict[str, Any]]:
    """
    Get top N most affected regions by total cases.
    
    Args:
        records: List of COVID-19 records
        n: Number of top regions to return
        
    Returns:
        List of top affected regions with statistics
    """
    by_region = aggregate_by_region(records)
    
    # Sort by total cases
    sorted_regions = sorted(
        by_region.values(),
        key=lambda x: x['total_cases'],
        reverse=True
    )
    
    return sorted_regions[:n]


def analyze_temporal_patterns(
    records: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Analyze temporal patterns in the data.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        Dictionary with temporal analysis
    """
    if not records:
        return {}
    
    sorted_records = sort_by_date(records)
    
    # Group by month
    monthly_data = {}
    for record in sorted_records:
        month_key = record['date'].strftime('%Y-%m')
        
        if month_key not in monthly_data:
            monthly_data[month_key] = {
                'cases': 0,
                'deaths': 0,
                'vaccinations': 0
            }
        
        monthly_data[month_key]['cases'] += record['cases']
        monthly_data[month_key]['deaths'] += record['deaths']
        monthly_data[month_key]['vaccinations'] += record['vaccinations']
    
    # Find peak month
    peak_month = max(monthly_data.items(), key=lambda x: x[1]['cases'])
    
    return {
        'total_months': len(monthly_data),
        'monthly_data': monthly_data,
        'peak_month': peak_month[0],
        'peak_cases': peak_month[1]['cases']
    }


# Example usage
if __name__ == "__main__":
    from data_processing.data_loader import load_covid_data
    from data_processing.data_transformations import convert_records_to_typed
    
    # Load and prepare data
    data_path = "../../data/covid_variants.csv"
    raw_data = load_covid_data(data_path)
    typed_data = convert_records_to_typed(raw_data)
    
    print("=== COVID-19 Variant Analysis ===\n")
    
    # Dominant variants by region
    print("=== Dominant Variants by Region ===")
    dominant = find_dominant_variant_by_region(typed_data)
    for region, (variant, cases) in list(dominant.items())[:5]:
        print(f"{region}: {variant} ({cases:,} cases)")
    
    # Top affected regions
    print("\n=== Top 5 Affected Regions ===")
    top_regions = get_top_affected_regions(typed_data, 5)
    for region_data in top_regions:
        print(f"{region_data['region']}: {region_data['total_cases']:,} cases, "
              f"{region_data['mortality_rate']:.2f}% mortality")
    
    # Case fatality rates by variant
    print("\n=== Case Fatality Rates by Variant ===")
    cfr = calculate_case_fatality_rate_by_variant(typed_data)
    for variant, rate in sorted(cfr.items(), key=lambda x: x[1], reverse=True):
        print(f"{variant}: {rate:.2f}%")
    
    # Emerging variants
    print("\n=== Emerging Variants (Last 30 Days) ===")
    emerging = identify_emerging_variants(typed_data, threshold_days=30)
    for variant_data in emerging[:5]:
        print(f"{variant_data['variant']}: {variant_data['growth_rate']:.1f}% growth rate")
    
    # Vaccination impact
    print("\n=== Vaccination Impact Analysis ===")
    vacc_impact = analyze_vaccination_impact(typed_data)
    for region, stats in list(vacc_impact.items())[:3]:
        print(f"{region}: {stats['vaccinations_per_case']:.1f} vacc/case, "
              f"{stats['mortality_rate']:.2f}% mortality")