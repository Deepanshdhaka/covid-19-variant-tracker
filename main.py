# File: main.py

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data_processing.data_loader import generate_mock_data, load_covid_data
from data_processing.data_transformations import (
    convert_records_to_typed, enrich_records_with_metrics,
    aggregate_by_region, aggregate_by_variant, calculate_variant_prevalence
)
from analysis.variant_analysis import (
    find_dominant_variant_by_region, calculate_case_fatality_rate_by_variant,
    get_top_affected_regions, identify_emerging_variants,
    analyze_vaccination_impact, analyze_temporal_patterns
)
from analysis.sql_queries import (
    create_database, insert_records, execute_all_queries
)
from visualization.dashboard import (
    generate_all_visualizations, create_dashboard_summary
)


def main():
    """Main execution function."""
    print("\n" + "=" * 80)
    print("COVID-19 VARIANT TRACKER".center(80))
    print("=" * 80 + "\n")
    
    # Setup paths
    data_dir = "data"
    output_dir = "outputs"
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    
    csv_path = os.path.join(data_dir, "covid_variants.csv")
    db_path = os.path.join(data_dir, "covid_variants.db")
    
    # Step 1: Generate mock data if needed
    print("Step 1: Data Generation")
    print("-" * 80)
    if not os.path.exists(csv_path):
        print("Generating mock COVID-19 data...")
        generate_mock_data(csv_path, num_records=1000)
    else:
        print(f"Using existing data: {csv_path}")
    print()
    
    # Step 2: Load data
    print("Step 2: Data Loading")
    print("-" * 80)
    raw_data = load_covid_data(csv_path)
    print()
    
    # Step 3: Transform data
    print("Step 3: Data Transformation")
    print("-" * 80)
    typed_data = convert_records_to_typed(raw_data)
    enriched_data = enrich_records_with_metrics(typed_data)
    print(f"✓ Converted and enriched {len(enriched_data)} records")
    print()
    
    # Step 4: Aggregate data
    print("Step 4: Data Aggregation")
    print("-" * 80)
    by_region = aggregate_by_region(enriched_data)
    by_variant = aggregate_by_variant(enriched_data)
    prevalence = calculate_variant_prevalence(enriched_data)
    print(f"✓ Aggregated by {len(by_region)} regions and {len(by_variant)} variants")
    print()
    
    # Step 5: Analysis
    print("Step 5: Variant Analysis")
    print("-" * 80)
    
    # Dominant variants
    dominant = find_dominant_variant_by_region(enriched_data)
    print("\n=== Dominant Variants by Region ===")
    for region, (variant, cases) in list(dominant.items())[:5]:
        print(f"  {region:15} → {variant:10} ({cases:,} cases)")
    
    # Top affected regions
    top_regions = get_top_affected_regions(enriched_data, n=5)
    print("\n=== Top 5 Affected Regions ===")
    for region_data in top_regions:
        print(f"  {region_data['region']:15} → {region_data['total_cases']:>10,} cases, "
              f"{region_data['mortality_rate']:>5.2f}% mortality")
    
    # Case fatality rates
    cfr = calculate_case_fatality_rate_by_variant(enriched_data)
    print("\n=== Case Fatality Rates by Variant ===")
    sorted_cfr = sorted(cfr.items(), key=lambda x: x[1], reverse=True)
    for variant, rate in sorted_cfr:
        print(f"  {variant:15} → {rate:>5.2f}%")
    
    # Emerging variants
    emerging = identify_emerging_variants(enriched_data, threshold_days=30)
    print("\n=== Emerging Variants (Last 30 Days) ===")
    for variant_data in emerging[:5]:
        print(f"  {variant_data['variant']:15} → {variant_data['growth_rate']:>6.1f}% growth")
    
    # Vaccination impact
    vacc_impact = analyze_vaccination_impact(enriched_data)
    print("\n=== Vaccination Impact (Top 3 Regions) ===")
    sorted_vacc = sorted(vacc_impact.items(), 
                        key=lambda x: x[1]['vaccinations_per_case'], 
                        reverse=True)[:3]
    for region, stats in sorted_vacc:
        print(f"  {region:15} → {stats['vaccinations_per_case']:.1f} vacc/case, "
              f"{stats['mortality_rate']:.2f}% mortality")
    
    # Temporal patterns
    temporal = analyze_temporal_patterns(enriched_data)
    print("\n=== Temporal Analysis ===")
    print(f"  Total months of data: {temporal['total_months']}")
    print(f"  Peak month: {temporal['peak_month']} ({temporal['peak_cases']:,} cases)")
    print()
    
    # Step 6: SQL Database
    print("Step 6: SQL Database Creation and Queries")
    print("-" * 80)
    create_database(db_path)
    insert_records(db_path, enriched_data)
    
    print("\nExecuting SQL queries...")
    sql_results = execute_all_queries(db_path)
    
    print(f"\n=== Sample SQL Query Result (Top Affected Regions) ===")
    for row in sql_results['Top Affected Regions'][:5]:
        print(f"  {row}")
    print()
    
    # Step 7: Visualizations
    print("Step 7: Generating Visualizations")
    print("-" * 80)
    generate_all_visualizations(enriched_data, output_dir)
    print()
    
    # Step 8: Dashboard
    print("Step 8: Dashboard Summary")
    print("-" * 80)
    dashboard = create_dashboard_summary(enriched_data)
    print(dashboard)
    print()
    
    # Final summary
    print("=" * 80)
    print("ANALYSIS COMPLETE".center(80))
    print("=" * 80)
    print(f"\n✓ Data processed: {len(enriched_data):,} records")
    print(f"✓ Regions analyzed: {len(by_region)}")
    print(f"✓ Variants tracked: {len(by_variant)}")
    print(f"✓ Visualizations saved to: {output_dir}/")
    print(f"✓ Database created at: {db_path}")
    print("\nThank you for using COVID-19 Variant Tracker!\n")


if __name__ == "__main__":
    main()