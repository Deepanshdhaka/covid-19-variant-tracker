# File: src/data_processing/data_loader.py
"""
Data loading utilities for COVID-19 variant data.
Handles CSV loading and initial data validation.
"""

import csv
from typing import List, Dict, Any
from datetime import datetime
import os


def read_csv_file(filepath: str) -> List[Dict[str, str]]:
    """
    Read CSV file and return list of dictionaries.
    
    Args:
        filepath: Path to CSV file
        
    Returns:
        List of dictionaries, one per row
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"CSV file not found: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        return list(reader)


def validate_record(record: Dict[str, str]) -> bool:
    """
    Validate a single COVID-19 record.
    
    Args:
        record: Dictionary representing one row
        
    Returns:
        True if valid, False otherwise
    """
    required_fields = ['date', 'region', 'variant', 'cases', 'deaths', 'vaccinations']
    
    # Check all required fields exist
    if not all(field in record for field in required_fields):
        return False
    
    # Check date format
    try:
        datetime.strptime(record['date'], '%Y-%m-%d')
    except ValueError:
        return False
    
    # Check numeric fields
    try:
        int(record['cases'])
        int(record['deaths'])
        int(record['vaccinations'])
    except ValueError:
        return False
    
    return True


def filter_valid_records(records: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    Filter out invalid records from dataset.
    
    Args:
        records: List of records
        
    Returns:
        List of valid records only
    """
    return [record for record in records if validate_record(record)]


def load_covid_data(filepath: str) -> List[Dict[str, str]]:
    """
    Load and validate COVID-19 data from CSV.
    
    Args:
        filepath: Path to CSV file
        
    Returns:
        List of valid COVID-19 records
    """
    records = read_csv_file(filepath)
    valid_records = filter_valid_records(records)
    
    print(f"Loaded {len(records)} records")
    print(f"Valid records: {len(valid_records)}")
    print(f"Invalid records: {len(records) - len(valid_records)}")
    
    return valid_records


def generate_mock_data(output_path: str, num_records: int = 1000) -> None:
    """
    Generate mock COVID-19 variant data for testing.
    
    Args:
        output_path: Path where to save the CSV file
        num_records: Number of records to generate
    """
    import random
    from datetime import timedelta
    
    regions = ['USA', 'UK', 'Germany', 'France', 'Italy', 'Spain', 'Canada', 'Australia']
    variants = ['Alpha', 'Beta', 'Gamma', 'Delta', 'Omicron', 'BA.2', 'BA.5', 'XBB']
    
    # Start date
    start_date = datetime(2023, 1, 1)
    
    records = []
    
    for i in range(num_records):
        # Generate date (spread over 365 days)
        date = start_date + timedelta(days=i % 365)
        region = random.choice(regions)
        variant = random.choice(variants)
        
        # Make Omicron and its subvariants more common
        if random.random() < 0.5:
            variant = random.choice(['Omicron', 'BA.2', 'BA.5', 'XBB'])
        
        # Generate realistic numbers
        base_cases = random.randint(100, 10000)
        cases = base_cases
        deaths = int(cases * random.uniform(0.001, 0.02))  # 0.1% to 2% mortality
        vaccinations = random.randint(1000, 50000)
        
        records.append({
            'date': date.strftime('%Y-%m-%d'),
            'region': region,
            'variant': variant,
            'cases': str(cases),
            'deaths': str(deaths),
            'vaccinations': str(vaccinations)
        })
    
    # Write to CSV
    with open(output_path, 'w', newline='', encoding='utf-8') as file:
        fieldnames = ['date', 'region', 'variant', 'cases', 'deaths', 'vaccinations']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)
    
    print(f"Generated {num_records} mock records at {output_path}")


# Example usage
if __name__ == "__main__":
    # Generate mock data
    output_file = "../../data/covid_variants.csv"
    os.makedirs("../../data", exist_ok=True)
    
    generate_mock_data(output_file, num_records=1000)
    
    # Load the data
    data = load_covid_data(output_file)
    
    # Show sample
    print("\n=== Sample Records ===")
    for record in data[:3]:
        print(record)