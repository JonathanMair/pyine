# inepandas

[![PyPI version](https://badge.fury.io/py/inepandas.svg)](https://badge.fury.io/py/inepandas)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://github.com/JonathanMair/inepandas/actions/workflows/test.yml/badge.svg)](https://github.com/JonathanMair/inepandas/actions/workflows/test.yml)

A Python wrapper for the Spanish National Statistics Institute (INE) API.

**inepandas** provides convenient access to all statistical data and metadata published by the [Instituto Nacional de Estadística (INE)](https://www.ine.es/) of Spain, returning data as pandas DataFrames for easy analysis.

## Features

- 🐍 Pythonic interface to the INE JSON API
- 📊 Returns data as pandas DataFrames
- 🔍 Access to all INE statistical operations, tables, and series
- 🌐 Support for Spanish and English API responses
- ⚡ Simple and intuitive API design
- 🔧 Type hints for better IDE support

## Installation

```bash
pip install inepandas
```

Or with Poetry:

```bash
poetry add inepandas
```

## Quick Start

```python
import inepandas

# Get all available statistical operations
operations = inepandas.get_operations()
print(operations.head())

# Get data from the CPI (IPC) table - last 5 periods
cpi_data = inepandas.get_table_data(50902, nlast=5)
print(cpi_data)

# Get specific series data
cpi_annual = inepandas.get_series_data("IPC251856", nlast=12)
print(cpi_annual)
```

## Usage Guide

### Getting Metadata

#### List Available Operations

```python
import inepandas

# Get all operations
operations = inepandas.get_operations()

# Filter by geographic scope (1=regional, 0=national)
regional_ops = inepandas.get_operations(geo=1)

# Get a specific operation
ipc = inepandas.get_operation("IPC")  # or use ID: get_operation(25)
```

#### Explore Variables and Values

```python
# Get all variables used in an operation
variables = inepandas.get_variables(operation="IPC")

# Get possible values for a variable
provinces = inepandas.get_values(variable=115)  # Provinces

# Get values for a variable within a specific operation
ecoicop_groups = inepandas.get_values(variable=762, operation="IPC")
```

#### Find Tables

```python
# Get all tables for an operation
tables = inepandas.get_tables("IPC")
print(tables[["Id", "Nombre"]])

# Get table structure (selection groups)
groups = inepandas.get_table_groups(50902)

# Get values for a specific group
group_values = inepandas.get_table_group_values(50902, 110889)
```

### Getting Data

#### Table Data

```python
# Get last N periods
data = inepandas.get_table_data(50902, nlast=5)

# Get data for a date range
data = inepandas.get_table_data(
    50902,
    date_start="2024/01/01",
    date_end="2024/12/31"
)

# Get data with filters
data = inepandas.get_table_data(
    50913,  # CPI by region
    nlast=1,
    filters={70: 9027}  # Filter to Catalonia
)
```

#### Series Data

```python
# Get last N data points for a series
series = inepandas.get_series_data("IPC251856", nlast=12)

# Get series data for a date range
series = inepandas.get_series_data(
    "IPC251856",
    date_start="2023/01/01",
    date_end="2023/12/31"
)
```

#### Operation Data with Filters

For more complex queries, use `get_operation_data` with metadata filters:

```python
# Get CPI monthly variation for Madrid province, all ECOICOP groups
data = inepandas.get_operation_data(
    "IPC",
    periodicity=1,      # Monthly
    nlast=1,
    g1="115:29",        # Province: Madrid
    g2="3:84",          # Data type: monthly variation
    g3="762:",          # ECOICOP groups: all
)
```

### Using the Client Directly

For more control or to reuse connections:

```python
from inepandas import INEClient

# Using context manager (recommended)
with INEClient(language="EN") as client:
    operations = inepandas.get_operations(client=client)
    tables = inepandas.get_tables("IPC", client=client)
    data = inepandas.get_table_data(50902, nlast=5, client=client)

# Or manage manually
client = INEClient(language="ES", timeout=60)
try:
    data = inepandas.get_table_data(50902, client=client)
finally:
    client.close()
```

### Language Support

The API supports Spanish (ES) and English (EN) responses:

```python
from inepandas import INEClient

# Spanish (default)
with INEClient(language="ES") as client:
    ops = inepandas.get_operations(client=client)
    print(ops["Nombre"].iloc[0])  # "Índice de Precios de Consumo (IPC)"

# English
with INEClient(language="EN") as client:
    ops = inepandas.get_operations(client=client)
    print(ops["Nombre"].iloc[0])  # "Consumer Price Index (CPI)"
```

## API Reference

### Data Functions

| Function | Description |
|----------|-------------|
| `get_table_data(table_id, ...)` | Get data from a statistical table |
| `get_series_data(series_code, ...)` | Get data from a specific series |
| `get_operation_data(operation, ...)` | Get data using metadata filters |

### Metadata Functions

| Function | Description |
|----------|-------------|
| `get_operations()` | List all available operations |
| `get_operation(id)` | Get info about a specific operation |
| `get_variables(operation=None)` | List variables, optionally filtered |
| `get_values(variable, operation=None)` | Get values for a variable |
| `get_tables(operation)` | List tables for an operation |
| `get_table_groups(table_id)` | Get selection groups for a table |
| `get_table_group_values(table_id, group_id)` | Get values for a table group |
| `get_table_series(table_id)` | Get all series in a table |
| `get_series_metadata(series_code)` | Get metadata for a series |
| `get_series_values(series_code)` | Get values defining a series |
| `get_periodicities()` | List available periodicities |
| `get_publications(operation=None)` | List publications |
| `get_classifications(operation=None)` | List classifications |

## Common Table and Series IDs

| ID | Description |
|----|-------------|
| 50902 | CPI - National indices (general and ECOICOP groups) |
| 50908 | CPI - National indices at constant taxes |
| 50913 | CPI - Indices by autonomous community |
| IPC251852 | CPI - General index |
| IPC251855 | CPI - Monthly variation |
| IPC251856 | CPI - Annual variation |

## Error Handling

```python
from inepandas import get_table_data, NotFoundError, APIError, RateLimitError

try:
    data = get_table_data(99999999)  # Invalid table ID
except NotFoundError:
    print("Table not found")
except RateLimitError:
    print("Rate limit exceeded, try again later")
except APIError as e:
    print(f"API error: {e}")
```

## Development

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/inepandas.git
cd inepandas

# Install dependencies
poetry install

# Run tests
poetry run pytest

# Run tests with coverage
poetry run pytest --cov=inepandas

# Run linting
poetry run ruff check src tests
poetry run mypy src
```

### Running Integration Tests

Integration tests make real API calls and are skipped by default:

```bash
# Run all tests including integration
poetry run pytest -m integration
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [INE](https://www.ine.es/) for providing the public API
- [ineapir](https://github.com/es-ine/ineapir) - Official R package that inspired this project
- [ineware](https://github.com/rgameroe/ineware) - Another Python implementation

## Links

- [INE API Documentation](https://www.ine.es/dyngs/DAB/index.htm?cid=1099)
- [API Reference](https://www.ine.es/dyngs/DAB/index.htm?cid=1100)
- [PyPI Package](https://pypi.org/project/inepandas/)
