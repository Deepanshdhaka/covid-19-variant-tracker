# File: src/utils/functional_helpers.py
"""
Functional programming utilities for data processing.
Provides pure functions and higher-order functions for composable operations.
"""

from typing import Callable, TypeVar, List, Dict, Any, Tuple
from functools import reduce
from datetime import datetime, timedelta

T = TypeVar('T')
U = TypeVar('U')


def compose(*functions: Callable) -> Callable:
    """
    Compose multiple functions into a single function.
    Functions are applied right to left.
    
    Args:
        *functions: Variable number of functions to compose
        
    Returns:
        A composed function
        
    Example:
        >>> add_one = lambda x: x + 1
        >>> double = lambda x: x * 2
        >>> f = compose(double, add_one)
        >>> f(3)  # (3 + 1) * 2 = 8
        8
    """
    def composed(x):
        return reduce(lambda acc, f: f(acc), reversed(functions), x)
    return composed


def pipe(*functions: Callable) -> Callable:
    """
    Pipe multiple functions into a single function.
    Functions are applied left to right (more intuitive for data pipelines).
    
    Args:
        *functions: Variable number of functions to pipe
        
    Returns:
        A piped function
        
    Example:
        >>> add_one = lambda x: x + 1
        >>> double = lambda x: x * 2
        >>> f = pipe(add_one, double)
        >>> f(3)  # (3 + 1) * 2 = 8
        8
    """
    def piped(x):
        return reduce(lambda acc, f: f(acc), functions, x)
    return piped


def filter_map(predicate: Callable[[T], bool], 
               mapper: Callable[[T], U], 
               items: List[T]) -> List[U]:
    """
    Filter and map in a single pass for efficiency.
    
    Args:
        predicate: Function to test each item
        mapper: Function to transform each item
        items: List of items to process
        
    Returns:
        List of transformed items that passed the predicate
    """
    return [mapper(item) for item in items if predicate(item)]


def group_by(key_func: Callable[[T], str], items: List[T]) -> Dict[str, List[T]]:
    """
    Group items by a key function.
    
    Args:
        key_func: Function that extracts grouping key from each item
        items: List of items to group
        
    Returns:
        Dictionary mapping keys to lists of items
    """
    result: Dict[str, List[T]] = {}
    for item in items:
        key = key_func(item)
        if key not in result:
            result[key] = []
        result[key].append(item)
    return result


def partition(predicate: Callable[[T], bool], 
              items: List[T]) -> Tuple[List[T], List[T]]:
    """
    Partition a list into two lists based on a predicate.
    
    Args:
        predicate: Function to test each item
        items: List of items to partition
        
    Returns:
        Tuple of (items that pass, items that fail)
    """
    passed = []
    failed = []
    for item in items:
        if predicate(item):
            passed.append(item)
        else:
            failed.append(item)
    return passed, failed


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning default if denominator is zero.
    
    Args:
        numerator: Number to divide
        denominator: Number to divide by
        default: Default value if division by zero
        
    Returns:
        Result of division or default
    """
    return numerator / denominator if denominator != 0 else default


def calculate_percentage(part: float, whole: float) -> float:
    """
    Calculate percentage safely.
    
    Args:
        part: Part value
        whole: Whole value
        
    Returns:
        Percentage (0-100)
    """
    return safe_divide(part * 100, whole, 0.0)


def parse_date(date_str: str) -> datetime:
    """
    Parse date string to datetime object.
    
    Args:
        date_str: Date string in YYYY-MM-DD format
        
    Returns:
        datetime object
    """
    return datetime.strptime(date_str, '%Y-%m-%d')


def format_date(date_obj: datetime) -> str:
    """
    Format datetime object to string.
    
    Args:
        date_obj: datetime object
        
    Returns:
        Date string in YYYY-MM-DD format
    """
    return date_obj.strftime('%Y-%m-%d')


def flatten(nested_list: List[List[T]]) -> List[T]:
    """
    Flatten a nested list into a single list.
    
    Args:
        nested_list: List of lists
        
    Returns:
        Flattened list
    """
    return [item for sublist in nested_list for item in sublist]


def unique(items: List[T]) -> List[T]:
    """
    Get unique items from a list while preserving order.
    
    Args:
        items: List of items
        
    Returns:
        List of unique items
    """
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


# Example usage
if __name__ == "__main__":
    # Demonstrate composition
    print("=== Function Composition ===")
    add_ten = lambda x: x + 10
    multiply_by_two = lambda x: x * 2
    
    result = pipe(add_ten, multiply_by_two)(5)
    print(f"Pipe result: {result}")  # (5 + 10) * 2 = 30
    
    # Demonstrate filter_map
    print("\n=== Filter and Map ===")
    numbers = [1, 2, 3, 4, 5, 6]
    result = filter_map(lambda x: x % 2 == 0, lambda x: x ** 2, numbers)
    print(f"Even numbers squared: {result}")  # [4, 16, 36]
    
    # Demonstrate group_by
    print("\n=== Group By ===")
    records = [
        {'region': 'USA', 'cases': 100},
        {'region': 'UK', 'cases': 50},
        {'region': 'USA', 'cases': 200}
    ]
    grouped = group_by(lambda r: r['region'], records)
    print(f"Grouped by region: {grouped}")
    
    # Demonstrate safe operations
    print("\n=== Safe Operations ===")
    print(f"Safe divide: {safe_divide(10, 2)}")  # 5.0
    print(f"Safe divide by zero: {safe_divide(10, 0, -1)}")  # -1
    print(f"Percentage: {calculate_percentage(25, 100)}")  # 25.0