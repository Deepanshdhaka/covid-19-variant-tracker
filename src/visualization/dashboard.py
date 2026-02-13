# File: src/visualization/dashboard.py

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from typing import List, Dict, Any
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_processing.data_transformations import (
    aggregate_by_region, aggregate_by_variant, sort_by_date, group_by
)


def plot_variant_distribution(
    records: List[Dict[str, Any]],
    output_path: str = None
) -> None:
    """
    Create a pie chart showing variant distribution.
    
    Args:
        records: List of COVID-19 records
        output_path: Path to save the plot (optional)
    """
    by_variant = aggregate_by_variant(records)
    
    variants = list(by_variant.keys())
    cases = [stats['total_cases'] for stats in by_variant.values()]
    
    plt.figure(figsize=(10, 8))
    plt.pie(cases, labels=variants, autopct='%1.1f%%', startangle=90)
    plt.title('COVID-19 Variant Distribution by Cases', fontsize=16, fontweight='bold')
    plt.axis('equal')
    
    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved variant distribution chart to {output_path}")
    else:
        plt.show()
    
    plt.close()


def plot_cases_over_time(
    records: List[Dict[str, Any]],
    output_path: str = None
) -> None:
    """
    Create a line chart showing cases over time.
    
    Args:
        records: List of COVID-19 records
        output_path: Path to save the plot (optional)
    """
    sorted_records = sort_by_date(records)
    
    # Aggregate by date
    daily_data = {}
    for record in sorted_records:
        date_str = record['date'].strftime('%Y-%m-%d')
        if date_str not in daily_data:
            daily_data[date_str] = 0
        daily_data[date_str] += record['cases']
    
    dates = [datetime.strptime(d, '%Y-%m-%d') for d in sorted(daily_data.keys())]
    cases = [daily_data[d.strftime('%Y-%m-%d')] for d in dates]
    
    plt.figure(figsize=(12, 6))
    plt.plot(dates, cases, linewidth=2, color='#e74c3c')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Total Cases', fontsize=12)
    plt.title('COVID-19 Cases Over Time', fontsize=16, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.gca().xaxis.set_major_locator(mdates.MonthLocator(interval=1))
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved cases over time chart to {output_path}")
    else:
        plt.show()
    
    plt.close()


def plot_top_regions_bar_chart(
    records: List[Dict[str, Any]],
    top_n: int = 10,
    output_path: str = None
) -> None:
    """
    Create a bar chart of top affected regions.
    
    Args:
        records: List of COVID-19 records
        top_n: Number of top regions to show
        output_path: Path to save the plot (optional)
    """
    by_region = aggregate_by_region(records)
    
    # Sort and get top N
    sorted_regions = sorted(
        by_region.items(),
        key=lambda x: x[1]['total_cases'],
        reverse=True
    )[:top_n]
    
    regions = [r[0] for r in sorted_regions]
    cases = [r[1]['total_cases'] for r in sorted_regions]
    
    plt.figure(figsize=(12, 6))
    bars = plt.barh(regions, cases, color='#3498db')
    plt.xlabel('Total Cases', fontsize=12)
    plt.ylabel('Region', fontsize=12)
    plt.title(f'Top {top_n} Most Affected Regions', fontsize=16, fontweight='bold')
    plt.grid(axis='x', alpha=0.3)
    
    # Add value labels on bars
    for i, bar in enumerate(bars):
        width = bar.get_width()
        plt.text(width, bar.get_y() + bar.get_height()/2, 
                f'{int(width):,}',
                ha='left', va='center', fontsize=10)
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved top regions chart to {output_path}")
    else:
        plt.show()
    
    plt.close()


def plot_mortality_rates_by_variant(
    records: List[Dict[str, Any]],
    output_path: str = None
) -> None:
    """
    Create a bar chart comparing mortality rates across variants.
    
    Args:
        records: List of COVID-19 records
        output_path: Path to save the plot (optional)
    """
    by_variant = aggregate_by_variant(records)
    
    variants = list(by_variant.keys())
    mortality_rates = [stats['mortality_rate'] for stats in by_variant.values()]
    
    # Sort by mortality rate
    sorted_data = sorted(zip(variants, mortality_rates), key=lambda x: x[1], reverse=True)
    variants, mortality_rates = zip(*sorted_data)
    
    plt.figure(figsize=(12, 6))
    bars = plt.bar(variants, mortality_rates, color='#e74c3c')
    plt.xlabel('Variant', fontsize=12)
    plt.ylabel('Mortality Rate (%)', fontsize=12)
    plt.title('Case Fatality Rate by Variant', fontsize=16, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, height,
                f'{height:.2f}%',
                ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved mortality rates chart to {output_path}")
    else:
        plt.show()
    
    plt.close()


def plot_variant_trends_over_time(
    records: List[Dict[str, Any]],
    output_path: str = None
) -> None:
    """
    Create a stacked area chart showing variant trends over time.
    
    Args:
        records: List of COVID-19 records
        output_path: Path to save the plot (optional)
    """
    sorted_records = sort_by_date(records)
    
    # Group by date and variant
    date_variant_data = {}
    all_variants = set()
    
    for record in sorted_records:
        date_str = record['date'].strftime('%Y-%m-%d')
        variant = record['variant']
        all_variants.add(variant)
        
        if date_str not in date_variant_data:
            date_variant_data[date_str] = {}
        
        if variant not in date_variant_data[date_str]:
            date_variant_data[date_str][variant] = 0
        
        date_variant_data[date_str][variant] += record['cases']
    
    # Prepare data for plotting
    dates = sorted(date_variant_data.keys())
    date_objects = [datetime.strptime(d, '%Y-%m-%d') for d in dates]
    
    variant_series = {}
    for variant in all_variants:
        variant_series[variant] = [
            date_variant_data[date].get(variant, 0) for date in dates
        ]
    
    plt.figure(figsize=(14, 7))
    
    # Create stacked area chart
    plt.stackplot(date_objects, *variant_series.values(), 
                 labels=variant_series.keys(), alpha=0.8)
    
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Cases', fontsize=12)
    plt.title('Variant Trends Over Time', fontsize=16, fontweight='bold')
    plt.legend(loc='upper left', fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.gca().xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved variant trends chart to {output_path}")
    else:
        plt.show()
    
    plt.close()


def create_dashboard_summary(records: List[Dict[str, Any]]) -> str:
    """
    Create a text-based dashboard summary.
    
    Args:
        records: List of COVID-19 records
        
    Returns:
        Formatted dashboard string
    """
    total_cases = sum(r['cases'] for r in records)
    total_deaths = sum(r['deaths'] for r in records)
    total_vaccinations = sum(r['vaccinations'] for r in records)
    
    by_region = aggregate_by_region(records)
    by_variant = aggregate_by_variant(records)
    
    summary = []
    summary.append("=" * 80)
    summary.append("COVID-19 VARIANT TRACKER DASHBOARD".center(80))
    summary.append("=" * 80)
    summary.append("")
    
    summary.append("OVERALL STATISTICS")
    summary.append("-" * 80)
    summary.append(f"Total Records:        {len(records):,}")
    summary.append(f"Total Cases:          {total_cases:,}")
    summary.append(f"Total Deaths:         {total_deaths:,}")
    summary.append(f"Total Vaccinations:   {total_vaccinations:,}")
    summary.append(f"Overall Mortality:    {(total_deaths/total_cases*100):.2f}%")
    summary.append("")
    
    summary.append("TOP 5 AFFECTED REGIONS")
    summary.append("-" * 80)
    top_regions = sorted(by_region.items(), key=lambda x: x[1]['total_cases'], reverse=True)[:5]
    for i, (region, stats) in enumerate(top_regions, 1):
        summary.append(f"{i}. {region:15} - {stats['total_cases']:>10,} cases, "
                      f"{stats['mortality_rate']:>6.2f}% mortality")
    summary.append("")
    
    summary.append("VARIANT DISTRIBUTION")
    summary.append("-" * 80)
    sorted_variants = sorted(by_variant.items(), key=lambda x: x[1]['total_cases'], reverse=True)
    for variant, stats in sorted_variants:
        pct = (stats['total_cases'] / total_cases) * 100
        summary.append(f"{variant:15} - {stats['total_cases']:>10,} cases ({pct:>5.1f}%), "
                      f"{stats['mortality_rate']:>6.2f}% CFR")
    
    summary.append("")
    summary.append("=" * 80)
    
    return "\n".join(summary)


def generate_all_visualizations(
    records: List[Dict[str, Any]],
    output_dir: str = "../../outputs"
) -> None:
    """
    Generate all visualizations and save to output directory.
    
    Args:
        records: List of COVID-19 records
        output_dir: Directory to save visualizations
    """
    os.makedirs(output_dir, exist_ok=True)
    
    print("\n=== Generating Visualizations ===\n")
    
    plot_variant_distribution(records, os.path.join(output_dir, "variant_distribution.png"))
    plot_cases_over_time(records, os.path.join(output_dir, "cases_over_time.png"))
    plot_top_regions_bar_chart(records, 10, os.path.join(output_dir, "top_regions.png"))
    plot_mortality_rates_by_variant(records, os.path.join(output_dir, "mortality_by_variant.png"))
    plot_variant_trends_over_time(records, os.path.join(output_dir, "variant_trends.png"))
    
    # Create and save dashboard summary
    summary = create_dashboard_summary(records)
    summary_path = os.path.join(output_dir, "dashboard_summary.txt")
    with open(summary_path, 'w') as f:
        f.write(summary)
    print(f"Saved dashboard summary to {summary_path}")
    
    print("\n=== All visualizations generated ===\n")


# Example usage
if __name__ == "__main__":
    from data_processing.data_loader import load_covid_data
    from data_processing.data_transformations import convert_records_to_typed
    
    # Load data
    data_path = "../../data/covid_variants.csv"
    raw_data = load_covid_data(data_path)
    typed_data = convert_records_to_typed(raw_data)
    
    # Generate all visualizations
    generate_all_visualizations(typed_data)
    
    # Print dashboard summary
    print(create_dashboard_summary(typed_data))