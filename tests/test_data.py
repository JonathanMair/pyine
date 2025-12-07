"""Tests for the data module."""

from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from inepandas import data


class TestParseDateParam:
    """Tests for _parse_date_param helper function."""

    def test_none_dates_returns_none(self):
        """Test that None dates return None."""
        result = data._parse_date_param(None, None)
        assert result is None

    def test_start_date_only(self):
        """Test parsing with start date only."""
        result = data._parse_date_param("2024/01/01", None)
        assert result == "20240101:"

    def test_end_date_only(self):
        """Test parsing with end date only."""
        result = data._parse_date_param(None, "2024/12/31")
        assert result == ":20241231"

    def test_both_dates(self):
        """Test parsing with both dates."""
        result = data._parse_date_param("2024/01/01", "2024/12/31")
        assert result == "20240101:20241231"

    def test_date_with_dashes(self):
        """Test parsing dates with dashes."""
        result = data._parse_date_param("2024-01-01", "2024-12-31")
        assert result == "20240101:20241231"

    def test_date_without_separators(self):
        """Test parsing dates without separators."""
        result = data._parse_date_param("20240101", "20241231")
        assert result == "20240101:20241231"


class TestFlattenSeriesData:
    """Tests for _flatten_series_data helper function."""

    def test_empty_list_returns_empty_dataframe(self):
        """Test that empty list returns empty DataFrame."""
        result = data._flatten_series_data([])
        assert isinstance(result, pd.DataFrame)
        assert result.empty

    def test_flattens_nested_data(self, sample_table_data_response):
        """Test that nested data is flattened correctly."""
        result = data._flatten_series_data(sample_table_data_response)

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2  # One data point per series
        assert "COD" in result.columns
        assert "Nombre" in result.columns
        assert "Valor" in result.columns

    def test_handles_single_data_point(self, sample_series_data_response):
        """Test flattening series with multiple data points."""
        result = data._flatten_series_data([sample_series_data_response])

        assert len(result) == 2  # Two data points in the sample
        assert result.iloc[0]["COD"] == "IPC251856"


class TestProcessDataframe:
    """Tests for _process_dataframe helper function."""

    def test_empty_dataframe_returns_empty(self):
        """Test that empty DataFrame returns empty."""
        df = pd.DataFrame()
        result = data._process_dataframe(df)
        assert result.empty

    def test_converts_fecha_to_datetime(self):
        """Test that Fecha column is converted to datetime."""
        df = pd.DataFrame({"Fecha": [1719788400000]})
        result = data._process_dataframe(df)

        assert pd.api.types.is_datetime64_any_dtype(result["Fecha"])

    def test_converts_valor_to_numeric(self):
        """Test that Valor column is converted to numeric."""
        df = pd.DataFrame({"Valor": ["2.8", "3.4"]})
        result = data._process_dataframe(df)

        assert pd.api.types.is_numeric_dtype(result["Valor"])

    def test_converts_anyo_to_int(self):
        """Test that Anyo column is converted to integer."""
        df = pd.DataFrame({"Anyo": ["2024", "2023"]})
        result = data._process_dataframe(df)

        assert result["Anyo"].dtype == "Int64"


class TestGetTableData:
    """Tests for get_table_data function."""

    def test_returns_dataframe(self, sample_table_data_response):
        """Test that get_table_data returns a DataFrame."""
        with patch.object(data, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_table_data_response
            mock_client_class.return_value = mock_client

            result = data.get_table_data(50902)

            assert isinstance(result, pd.DataFrame)
            assert len(result) > 0

    def test_passes_nlast_parameter(self, sample_table_data_response):
        """Test that nlast parameter is passed correctly."""
        with patch.object(data, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_table_data_response
            mock_client_class.return_value = mock_client

            data.get_table_data(50902, nlast=5)

            call_kwargs = mock_client.get.call_args.kwargs
            assert call_kwargs["nult"] == 5

    def test_passes_date_parameters(self, sample_table_data_response):
        """Test that date parameters are passed correctly."""
        with patch.object(data, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_table_data_response
            mock_client_class.return_value = mock_client

            data.get_table_data(
                50902,
                date_start="2024/01/01",
                date_end="2024/12/31",
            )

            call_kwargs = mock_client.get.call_args.kwargs
            assert call_kwargs["date"] == "20240101:20241231"

    def test_friendly_output_default(self, sample_table_data_response):
        """Test that friendly output is enabled by default."""
        with patch.object(data, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_table_data_response
            mock_client_class.return_value = mock_client

            data.get_table_data(50902)

            call_kwargs = mock_client.get.call_args.kwargs
            assert "A" in call_kwargs.get("tip", "")

    def test_metadata_flag(self, sample_table_data_response):
        """Test that metadata flag adds M to tip parameter."""
        with patch.object(data, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_table_data_response
            mock_client_class.return_value = mock_client

            data.get_table_data(50902, metadata=True)

            call_kwargs = mock_client.get.call_args.kwargs
            assert "M" in call_kwargs.get("tip", "")

    def test_empty_response_returns_empty_dataframe(self):
        """Test that empty response returns empty DataFrame."""
        with patch.object(data, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = []
            mock_client_class.return_value = mock_client

            result = data.get_table_data(50902)

            assert isinstance(result, pd.DataFrame)
            assert result.empty


class TestGetSeriesData:
    """Tests for get_series_data function."""

    def test_returns_dataframe(self, sample_series_data_response):
        """Test that get_series_data returns a DataFrame."""
        with patch.object(data, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_series_data_response
            mock_client_class.return_value = mock_client

            result = data.get_series_data("IPC251856")

            assert isinstance(result, pd.DataFrame)
            assert len(result) == 2  # Two data points in sample

    def test_correct_endpoint_called(self, sample_series_data_response):
        """Test that DATOS_SERIE endpoint is called."""
        with patch.object(data, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_series_data_response
            mock_client_class.return_value = mock_client

            data.get_series_data("IPC251856", nlast=12)

            mock_client.get.assert_called_once()
            call_args = mock_client.get.call_args
            assert call_args.args[0] == "DATOS_SERIE"
            assert call_args.args[1] == "IPC251856"


class TestGetOperationData:
    """Tests for get_operation_data function."""

    def test_passes_filter_groups(self, sample_table_data_response):
        """Test that filter groups are passed correctly."""
        with patch.object(data, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_table_data_response
            mock_client_class.return_value = mock_client

            data.get_operation_data(
                "IPC",
                periodicity=1,
                g1="115:29",
                g2="3:84",
            )

            call_kwargs = mock_client.get.call_args.kwargs
            assert call_kwargs["p"] == 1
            assert call_kwargs["g1"] == "115:29"
            assert call_kwargs["g2"] == "3:84"


class TestIntegration:
    """Integration tests for data functions.
    
    These tests make real API calls.
    """

    @pytest.mark.integration
    def test_get_table_data_real(self):
        """Test get_table_data with real API."""
        result = data.get_table_data(50902, nlast=1)

        assert isinstance(result, pd.DataFrame)
        assert len(result) > 0
        assert "Valor" in result.columns

    @pytest.mark.integration
    def test_get_series_data_real(self):
        """Test get_series_data with real API."""
        result = data.get_series_data("IPC251856", nlast=5)

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 5
        assert "Valor" in result.columns

    @pytest.mark.integration
    def test_get_series_data_with_dates(self):
        """Test get_series_data with date range."""
        result = data.get_series_data(
            "IPC251856",
            date_start="2023/01/01",
            date_end="2023/12/31",
        )

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 12  # Monthly data for one year
