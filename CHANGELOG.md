# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2024-XX-XX

### Added

- Initial release
- `INEClient` class for HTTP communication with INE API
- Data retrieval functions:
  - `get_table_data()` - Get data from statistical tables
  - `get_series_data()` - Get data from specific series
  - `get_operation_data()` - Get data with metadata filters
- Metadata retrieval functions:
  - `get_operations()` - List available statistical operations
  - `get_operation()` - Get specific operation details
  - `get_variables()` - List variables
  - `get_values()` - Get values for variables
  - `get_tables()` - List tables for an operation
  - `get_table_groups()` - Get table selection groups
  - `get_table_group_values()` - Get values for table groups
  - `get_table_series()` - Get series in a table
  - `get_series_metadata()` - Get series metadata
  - `get_series_values()` - Get values defining a series
  - `get_periodicities()` - List available periodicities
  - `get_publications()` - List publications
  - `get_classifications()` - List classifications
- Support for Spanish (ES) and English (EN) API responses
- Automatic conversion of API responses to pandas DataFrames
- Custom exceptions for error handling
- Type hints throughout the codebase
- Comprehensive test suite

[Unreleased]: https://github.com/yourusername/pyine/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/yourusername/pyine/releases/tag/v0.1.0
