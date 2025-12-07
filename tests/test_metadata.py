"""Tests for the metadata module."""

from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from inepandas import metadata


class TestGetOperations:
    """Tests for get_operations function."""

    def test_returns_dataframe(self, sample_operations_response):
        """Test that get_operations returns a DataFrame."""
        with patch.object(metadata, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_operations_response
            mock_client_class.return_value = mock_client

            result = metadata.get_operations()

            assert isinstance(result, pd.DataFrame)
            assert len(result) == 2
            assert "Id" in result.columns
            assert "Nombre" in result.columns

    def test_passes_detail_parameter(self, sample_operations_response):
        """Test that detail parameter is passed to API."""
        with patch.object(metadata, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_operations_response
            mock_client_class.return_value = mock_client

            metadata.get_operations(detail=2)

            mock_client.get.assert_called_once_with(
                "OPERACIONES_DISPONIBLES", det=2
            )

    def test_passes_geo_parameter(self, sample_operations_response):
        """Test that geo parameter is passed to API."""
        with patch.object(metadata, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = sample_operations_response
            mock_client_class.return_value = mock_client

            metadata.get_operations(geo=1)

            mock_client.get.assert_called_once_with(
                "OPERACIONES_DISPONIBLES", det=0, geo=1
            )

    def test_uses_provided_client(self, sample_operations_response):
        """Test that provided client is used instead of creating new one."""
        mock_client = MagicMock()
        mock_client.get.return_value = sample_operations_response

        result = metadata.get_operations(client=mock_client)

        mock_client.get.assert_called_once()
        # Client should not be closed when provided externally
        mock_client.close.assert_not_called()


class TestGetOperation:
    """Tests for get_operation function."""

    def test_returns_dataframe_for_single_result(self):
        """Test that single operation result is wrapped in DataFrame."""
        single_op = {
            "Id": 25,
            "Cod_IOE": "30138",
            "Nombre": "Índice de Precios de Consumo (IPC)",
            "Codigo": "IPC",
        }

        with patch.object(metadata, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = single_op
            mock_client_class.return_value = mock_client

            result = metadata.get_operation("IPC")

            assert isinstance(result, pd.DataFrame)
            assert len(result) == 1
            assert result.iloc[0]["Codigo"] == "IPC"


class TestGetVariables:
    """Tests for get_variables function."""

    def test_calls_variables_endpoint(self):
        """Test that VARIABLES endpoint is called without operation."""
        with patch.object(metadata, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = []
            mock_client_class.return_value = mock_client

            metadata.get_variables()

            mock_client.get.assert_called_once_with("VARIABLES")

    def test_calls_variables_operation_endpoint(self):
        """Test that VARIABLES_OPERACION endpoint is called with operation."""
        with patch.object(metadata, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = []
            mock_client_class.return_value = mock_client

            metadata.get_variables(operation="IPC")

            mock_client.get.assert_called_once_with("VARIABLES_OPERACION", "IPC")


class TestGetValues:
    """Tests for get_values function."""

    def test_calls_valores_variable_endpoint(self):
        """Test that VALORES_VARIABLE endpoint is called without operation."""
        with patch.object(metadata, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = []
            mock_client_class.return_value = mock_client

            metadata.get_values(variable=115)

            mock_client.get.assert_called_once_with(
                "VALORES_VARIABLE", 115, det=0
            )

    def test_calls_valores_variableoperacion_endpoint(self):
        """Test that VALORES_VARIABLEOPERACION endpoint is called with operation."""
        with patch.object(metadata, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = []
            mock_client_class.return_value = mock_client

            metadata.get_values(variable=762, operation="IPC")

            mock_client.get.assert_called_once_with(
                "VALORES_VARIABLEOPERACION", "762/IPC", det=0
            )


class TestGetTables:
    """Tests for get_tables function."""

    def test_returns_dataframe(self):
        """Test that get_tables returns a DataFrame."""
        tables_response = [
            {"Id": 50902, "Nombre": "Índices nacionales"},
            {"Id": 50908, "Nombre": "Índices a impuestos constantes"},
        ]

        with patch.object(metadata, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = tables_response
            mock_client_class.return_value = mock_client

            result = metadata.get_tables("IPC")

            assert isinstance(result, pd.DataFrame)
            assert len(result) == 2


class TestGetPeriodicities:
    """Tests for get_periodicities function."""

    def test_returns_dataframe(self):
        """Test that get_periodicities returns a DataFrame."""
        periodicities = [
            {"Id": 1, "Nombre": "Mensual", "Codigo": "M"},
            {"Id": 3, "Nombre": "Trimestral", "Codigo": "T"},
            {"Id": 12, "Nombre": "Anual", "Codigo": "A"},
        ]

        with patch.object(metadata, "INEClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get.return_value = periodicities
            mock_client_class.return_value = mock_client

            result = metadata.get_periodicities()

            assert isinstance(result, pd.DataFrame)
            assert len(result) == 3
            assert 1 in result["Id"].values


class TestIntegration:
    """Integration tests for metadata functions.
    
    These tests make real API calls.
    """

    @pytest.mark.integration
    def test_get_operations_real(self):
        """Test get_operations with real API."""
        result = metadata.get_operations()
        assert isinstance(result, pd.DataFrame)
        assert len(result) > 0
        assert "IPC" in result["Codigo"].values

    @pytest.mark.integration
    def test_get_tables_real(self):
        """Test get_tables with real API."""
        result = metadata.get_tables("IPC")
        assert isinstance(result, pd.DataFrame)
        assert len(result) > 0
        # Check that the main CPI table is present
        assert 50902 in result["Id"].values
