# File: tests/test_core.py
"""
Comprehensive test suite for COVID-19 Variant Tracker.
Tests data loading, transformations, analysis, and visualizations.
"""

import pytest
from datetime import datetime
import sys
import os
import tempfile
import csv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils.functional_helpers import (
    compose, pipe, filter_map, group_by, safe_divide, calculate_percentage
)
from data_processing.data_loader import (
    validate_record, filter_valid_records, generate_mock_data, load_covid_data
)
from data_processing.data_transformations import (
    convert_to_typed_record, aggregate_by_region, aggregate_by_variant,
    calculate_variant_prevalence, sort_by_date
)
from analysis.variant_analysis import (
    find_dominant_variant_by_region, calculate_growth_rate,
    calculate_case_fatality_rate_by_variant, get_top_affected_regions
)


# === Test Functional Helpers ===

def test_compose():
    """Test function composition."""
    add_one = lambda x: x + 1
    double = lambda x: x * 2
    
    f = compose(double, add_one)
    assert f(3) == 8


def test_pipe():
    """Test function piping."""
    add_one = lambda x: x + 1
    double = lambda x: x * 2
    
    f = pipe(add_one, double)
    assert f(3) == 8


def test_filter_map():
    """Test filter and map combined."""
    nums = [1, 2, 3, 4, 5]
    result = filter_map(lambda x: x > 2, lambda x: x * 2, nums)
    assert result == [6, 8, 10]


def test_group_by():
    """Test grouping by key function."""
    items = [
        {'type': 'a', 'value': 1},
        {'type': 'b', 'value': 2},
        {'type': 'a', 'value': 3}
    ]
    grouped = group_by(lambda x: x['type'], items)
    assert len(grouped['a']) == 2
    assert len(grouped['b']) == 1


def test_safe_divide():
    """Test safe division."""
    assert safe_divide(10, 2) == 5.0
    assert safe_divide(10, 0, -1) == -1
    assert safe_divide(10, 0) == 0.0


def test_calculate_percentage():
    """Test percentage calculation."""
    assert calculate_percentage(25, 100) == 25.0
    assert calculate_percentage(1, 4) == 25.0
    assert calculate_percentage(10, 0) == 0.0


# === Test Data Loading ===

def test_validate_record_valid():
    """Test validation of valid record."""
    record = {
        'date': '2023-01-01',
        'region': 'USA',
        'variant': 'Omicron',
        'cases': '1000',
        'deaths': '10',
        'vaccinations': '5000'
    }
    assert validate_record(record) is True


def test_validate_record_invalid_date():
    """Test validation of record with invalid date."""
    record = {
        'date': 'invalid-date',
        'region': 'USA',
        'variant': 'Omicron',
        'cases': '1000',
        'deaths': '10',
        'vaccinations': '5000'
    }
    assert validate_record(record) is False


def test_validate_record_missing_field():
    """Test validation of record with missing field."""
    record = {
        'date': '2023-01-01',
        'region': 'USA',
        'variant': 'Omicron',
        'cases': '1000',
        'deaths': '10'
        # Missing vaccinations
    }
    assert validate_record(record) is False


def test_filter_valid_records():
    """Test filtering of valid records."""
    records = [
        {
            'date': '2023-01-01',
            'region': 'USA',
            'variant': 'Omicron',
            'cases': '1000',
            'deaths': '10',
            'vaccinations': '5000'
        },
        {
            'date': 'invalid',
            'region': 'UK',
            'variant': 'Delta',
            'cases': '500',
            'deaths': '5',
            'vaccinations': '2000'
        }
    ]
    valid = filter_valid_records(records)
    assert len(valid) == 1


def test_generate_mock_data():
    """Test mock data generation."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
        temp_path = f.name
    
    try:
        generate_mock_data(temp_path, num_records=100)
        assert os.path.exists(temp_path)
        
        # Load and verify
        with open(temp_path, 'r') as f:
            reader = csv.DictReader(f)
            records = list(reader)
            assert len(records) == 100
            assert validate_record(records[0])
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


# === Test Data Transformations ===

def test_convert_to_typed_record():
    """Test conversion to typed record."""
    record = {
        'date': '2023-01-01',
        'region': 'USA',
        'variant': 'Omicron',
        'cases': '1000',
        'deaths': '10',
        'vaccinations': '5000'
    }
    typed = convert_to_typed_record(record)
    
    assert isinstance(typed['date'], datetime)
    assert typed['cases'] == 1000
    assert typed['deaths'] == 10
    assert typed['vaccinations'] == 5000


def test_aggregate_by_region():
    """Test aggregation by region."""
    records = [
        {'region': 'USA', 'cases': 100, 'deaths': 5, 'vaccinations': 500},
        {'region': 'USA', 'cases': 200, 'deaths': 10, 'vaccinations': 1000},
        {'region': 'UK', 'cases': 150, 'deaths': 8, 'vaccinations': 750}
    ]
    
    result = aggregate_by_region(records)
    
    assert 'USA' in result
    assert 'UK' in result
    assert result['USA']['total_cases'] == 300
    assert result['UK']['total_cases'] == 150


def test_aggregate_by_variant():
    """Test aggregation by variant."""
    records = [
        {'variant': 'Omicron', 'cases': 100, 'deaths': 5},
        {'variant': 'Omicron', 'cases': 200, 'deaths': 10},
        {'variant': 'Delta', 'cases': 150, 'deaths': 15}
    ]
    
    result = aggregate_by_variant(records)
    
    assert 'Omicron' in result
    assert 'Delta' in result
    assert result['Omicron']['total_cases'] == 300
    assert result['Delta']['total_cases'] == 150


def test_calculate_variant_prevalence():
    """Test variant prevalence calculation."""
    records = [
        {'variant': 'Omicron', 'cases': 600},
        {'variant': 'Delta', 'cases': 300},
        {'variant': 'Alpha', 'cases': 100}
    ]
    
    prevalence = calculate_variant_prevalence(records)
    
    assert prevalence['Omicron'] == 60.0
    assert prevalence['Delta'] == 30.0
    assert prevalence['Alpha'] == 10.0


def test_sort_by_date():
    """Test sorting by date."""
    records = [
        {'date': datetime(2023, 1, 3), 'cases': 100},
        {'date': datetime(2023, 1, 1), 'cases': 200},
        {'date': datetime(2023, 1, 2), 'cases': 150}
    ]
    
    sorted_records = sort_by_date(records)
    
    assert sorted_records[0]['date'] == datetime(2023, 1, 1)
    assert sorted_records[1]['date'] == datetime(2023, 1, 2)
    assert sorted_records[2]['date'] == datetime(2023, 1, 3)


# === Test Analysis Functions ===

def test_find_dominant_variant_by_region():
    """Test finding dominant variant by region."""
    records = [
        {'region': 'USA', 'variant': 'Omicron', 'cases': 500},
        {'region': 'USA', 'variant': 'Delta', 'cases': 300},
        {'region': 'UK', 'variant': 'Delta', 'cases': 400},
        {'region': 'UK', 'variant': 'Omicron', 'cases': 200}
    ]
    
    dominant = find_dominant_variant_by_region(records)
    
    assert dominant['USA'][0] == 'Omicron'
    assert dominant['USA'][1] == 500
    assert dominant['UK'][0] == 'Delta'


def test_calculate_growth_rate():
    """Test growth rate calculation."""
    assert calculate_growth_rate(110, 100) == 10.0
    assert calculate_growth_rate(90, 100) == -10.0
    assert calculate_growth_rate(100, 0) == 100.0
    assert calculate_growth_rate(0, 0) == 0.0


def test_calculate_case_fatality_rate_by_variant():
    """Test CFR calculation by variant."""
    records = [
        {'variant': 'Omicron', 'cases': 1000, 'deaths': 10},
        {'variant': 'Omicron', 'cases': 2000, 'deaths': 20},
        {'variant': 'Delta', 'cases': 1000, 'deaths': 30}
    ]
    
    cfr = calculate_case_fatality_rate_by_variant(records)
    
    assert cfr['Omicron'] == 1.0  # 30 deaths / 3000 cases * 100
    assert cfr['Delta'] == 3.0    # 30 deaths / 1000 cases * 100


def test_get_top_affected_regions():
    """Test getting top affected regions."""
    records = [
        {'region': 'USA', 'cases': 1000, 'deaths': 10, 'vaccinations': 5000},
        {'region': 'UK', 'cases': 500, 'deaths': 5, 'vaccinations': 2000},
        {'region': 'Germany', 'cases': 800, 'deaths': 8, 'vaccinations': 4000}
    ]
    
    top_2 = get_top_affected_regions(records, n=2)
    
    assert len(top_2) == 2
    assert top_2[0]['region'] == 'USA'
    assert top_2[1]['region'] == 'Germany'


# === Integration Tests ===

def test_end_to_end_pipeline():
    """Test complete data pipeline."""
    # Create temporary CSV
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
        temp_path = f.name
    
    try:
        # Generate mock data
        generate_mock_data(temp_path, num_records=100)
        
        # Load data
        raw_data = load_covid_data(temp_path)
        assert len(raw_data) == 100
        
        # Convert to typed
        from data_processing.data_transformations import convert_records_to_typed
        typed_data = convert_records_to_typed(raw_data)
        assert len(typed_data) == 100
        
        # Aggregate
        by_region = aggregate_by_region(typed_data)
        assert len(by_region) > 0
        
        # Analyze
        cfr = calculate_case_fatality_rate_by_variant(typed_data)
        assert len(cfr) > 0
        
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


# Run tests with coverage
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=src", "--cov-report=term-missing"])