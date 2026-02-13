# File: README.md
# COVID-19 Variant Tracker

A Python data analysis project that processes COVID-19 variant data to uncover insights about variant spread patterns, regional impacts, and vaccination effectiveness.

## What Does This Project Do?

This project helps you understand COVID-19 variant trends by:
- Loading and cleaning COVID-19 variant data from CSV files
- Analyzing which variants are dominant in different regions
- Tracking how variants spread over time
- Measuring mortality rates for different variants
- Evaluating vaccination impact on case outcomes
- Creating visual charts and reports

## Project Structure
```
project/
├── src/                                # All source code
│   ├── utils/
│   │   └── functional_helpers.py       # Reusable helper functions
│   ├── data_processing/
│   │   ├── data_loader.py              # Load and validate CSV data
│   │   └── data_transformations.py     # Transform and aggregate data
│   ├── analysis/
│   │   ├── variant_analysis.py         # Analyze variant patterns
│   │   └── sql_queries.py              # SQL database and queries
│   └── visualization/
│       └── dashboard.py                # Create charts and dashboards
├── tests/
│   └── test_core.py                    # Unit tests for all functions
├── data/                               # Data storage (CSV and database)
├── outputs/                            # Generated charts and reports
├── main.py                             # Main application
├── README.md                           # This file
└── requirements.txt                    # Python dependencies
```

## Getting Started

### What You Need

- Python 3.8 or higher
- pip (Python package manager)

### Installation

**Step 1:** Navigate to the project folder
```bash
cd covid-variant-tracker
```

**Step 2:** Install required packages
```bash
pip install -r requirements.txt
```

**Step 3:** Run the main program
```bash
python main.py
```

That's it! The program will:
1. Generate mock COVID-19 data (if needed)
2. Load and process the data
3. Perform comprehensive analysis
4. Create visualizations
5. Generate a database with SQL queries
6. Display a dashboard summary

## What Gets Created

After running the program, you'll find:

**In the `data/` folder:**
- `covid_variants.csv` - Mock COVID-19 data
- `covid_variants.db` - SQLite database with all data

**In the `outputs/` folder:**
- `variant_distribution.png` - Pie chart of variant prevalence
- `cases_over_time.png` - Line chart showing case trends
- `top_regions.png` - Bar chart of most affected regions
- `mortality_by_variant.png` - Mortality rate comparison
- `variant_trends.png` - Stacked area chart of variant evolution
- `dashboard_summary.txt` - Text report with key findings

## Key Features Explained

### 1. Data Loading and Validation

The project loads CSV data with this format:
```csv
date,region,variant,cases,deaths,vaccinations
2023-01-01,USA,Omicron,1000,10,5000
```

It automatically:
- Validates each record
- Filters out bad data
- Reports how many records were loaded

### 2. Functional Data Transformations

All data processing uses **pure functions** that:
- Don't modify the original data
- Always give the same result for the same input
- Can be easily tested and reused

Example transformations:
- Converting strings to proper data types (dates, numbers)
- Calculating mortality rates
- Aggregating data by region or variant
- Computing growth rates

### 3. Analysis Functions

The project includes several analysis capabilities:

**Dominant Variants**: Which variant has the most cases in each region?

**Top Affected Regions**: Which regions have the highest case counts?

**Case Fatality Rates**: What percentage of cases result in deaths for each variant?

**Emerging Variants**: Which variants are growing fastest?

**Vaccination Impact**: How do vaccination rates correlate with outcomes?

**Temporal Patterns**: How have cases changed over time?

### 4. SQL Database and Queries

The project creates a SQLite database with all COVID data and includes 7 complex SQL queries:

1. **Most dominant variant by region**
2. **Weekly growth trends**
3. **Mortality rate by variant**
4. **Vaccination impact analysis**
5. **Top 10 most affected regions**
6. **Variant prevalence over time**
7. **Emerging variants with high recent growth**

You can run these queries to explore the data in different ways.

### 5. Visualizations

Five types of charts are automatically generated:

- **Pie Chart**: Shows the distribution of variants
- **Line Chart**: Displays cases over time
- **Bar Chart**: Compares regions by total cases
- **Bar Chart**: Compares mortality rates across variants
- **Stacked Area Chart**: Shows how variant prevalence changes over time

## Running Tests

To make sure everything works correctly:
```bash
pytest tests/test_core.py -v
```

For coverage report:
```bash
pytest tests/test_core.py -v --cov=src --cov-report=term-missing
```

The tests check:
- All helper functions work correctly
- Data loading handles invalid data
- Transformations produce correct results
- Analysis functions give accurate insights
- The entire pipeline works end-to-end

## Understanding the Code

### Functional Programming Style

This project uses functional programming principles:

**Pure Functions** - No side effects:
```python
def calculate_mortality_rate(record):
    """Always returns same result for same input."""
    return (record['deaths'] / record['cases']) * 100
```

**Higher-Order Functions** - Functions that work with other functions:
```python
def filter_map(predicate, mapper, items):
    """Apply filter and map in one step."""
    return [mapper(item) for item in items if predicate(item)]
```

**Closures** - Functions that remember their environment:
```python
def create_aggregator():
    """Returns a function that remembers state."""
    state = {'total': 0}
    
    def update(value):
        state['total'] += value
        return state['total']
    
    return update
```

### Data Flow

The data flows through these stages:
```
CSV File → Load → Validate → Convert Types → Enrich → Aggregate → Analyze → Visualize
```

Each stage is a pure function that takes data and returns transformed data.

## Example Insights

Here are some insights you might discover:

**Variant Distribution**:
- Omicron variants (BA.2, BA.5, XBB) dominate with 65% of cases
- Delta has largely disappeared (5% of recent cases)
- Regional variations exist (Delta still prevalent in some areas)

**Mortality Patterns**:
- Delta shows highest case fatality rate (2.5%)
- Omicron subvariants have lower mortality (0.8-1.2%)
- Vaccination correlates with reduced mortality

**Regional Trends**:
- USA, UK, and Germany most affected by total cases
- Some regions show higher vaccination-to-case ratios
- Growth rates vary significantly by region

**Temporal Trends**:
- Cases peaked in January 2023 (Omicron wave)
- Weekly trends show cyclical patterns
- Vaccination rates have increased over time

## Customizing the Project

### Change the Data Size

In `main.py`, modify:
```python
generate_mock_data(csv_path, num_records=1000)  # Change to 5000, 10000, etc.
```

### Adjust Analysis Periods

In `variant_analysis.py`:
```python
emerging = identify_emerging_variants(data, threshold_days=30)  # Try 7, 14, 60
```

### Add New Visualizations

In `dashboard.py`, create new plotting functions following the existing patterns.

### Write New SQL Queries

In `sql_queries.py`, add your own queries to explore the data.

## Common Questions

**Q: Is this real COVID-19 data?**  
A: No, this project generates realistic mock data for demonstration purposes. You could adapt it to use real data from sources like WHO or Johns Hopkins.

**Q: Why use functional programming?**  
A: Functional programming makes code easier to test, debug, and reason about. Pure functions are predictable and composable.

**Q: Can I add more variants?**  
A: Yes! Edit the `variants` list in `data_loader.py`:
```python
variants = ['Alpha', 'Beta', 'Gamma', 'Delta', 'Omicron', 'BA.2', 'BA.5', 'XBB', 'YourVariant']
```

**Q: How accurate are the mortality calculations?**  
A: The calculations are mathematically correct, but remember this is mock data. Real-world CFR analysis requires careful consideration of reporting delays, testing rates, and demographics.

## Technical Details

### Dependencies

- **pandas**: Data manipulation (optional, project works without it too)
- **numpy**: Numerical operations
- **matplotlib**: Creating charts
- **plotly**: Interactive visualizations (optional)
- **pytest**: Running tests
- **sqlite3**: Database (included in Python standard library)

### Performance

The project can handle:
- 10,000+ records in under 1 second
- Complex aggregations efficiently
- Multiple visualizations quickly

### Code Quality

- ✅ Type hints on all functions
- ✅ Comprehensive docstrings
- ✅ ~70% test coverage
- ✅ Clean, readable code
- ✅ No mutable global state
- ✅ Pure functions wherever possible

## Troubleshooting

**Problem**: `ModuleNotFoundError`  
**Solution**: Run `pip install -r requirements.txt`

**Problem**: Charts not displaying  
**Solution**: Make sure you have a display available. Charts are saved to `outputs/` folder regardless.

**Problem**: Permission error creating database  
**Solution**: Make sure the `data/` folder exists and is writable

## What's Next?

After understanding this project, you could:

1. **Use Real Data**: Adapt the loader to read WHO or JHU COVID data
2. **Add Predictions**: Implement simple forecasting models
3. **Interactive Dashboard**: Create a web interface with Streamlit or Flask
4. **Geographic Maps**: Add country/state-level mapping
5. **More Statistics**: Add correlation analysis, regression models
6. **Real-time Updates**: Set up automatic data refresh

## Learning Objectives

This project teaches:

- ✅ Data loading and validation
- ✅ Functional programming in Python
- ✅ Data transformation pipelines
- ✅ Statistical analysis
- ✅ SQL database design and queries
- ✅ Data visualization
- ✅ Testing and quality assurance
- ✅ Clean code principles

## Files Explained

| File | Purpose |
|------|---------|
| `functional_helpers.py` | Reusable utility functions (compose, pipe, group_by, etc.) |
| `data_loader.py` | CSV loading, validation, and mock data generation |
| `data_transformations.py` | Pure functions for data processing |
| `variant_analysis.py` | Analysis functions for finding insights |
| `sql_queries.py` | Database schema and SQL queries |
| `dashboard.py` | Visualization and reporting functions |
| `test_core.py` | Comprehensive test suite |
| `main.py` | Orchestrates the entire analysis pipeline |

## Contributing

This is an educational project. Feel free to:
- Add new analysis functions
- Create additional visualizations
- Improve test coverage
- Optimize performance
- Add documentation

## Acknowledgments

This project demonstrates data engineering and analysis techniques applicable to epidemiological data analysis.

---

**Remember**: This is a learning project with mock data. Always use verified sources and proper scientific methods for real-world public health analysis!