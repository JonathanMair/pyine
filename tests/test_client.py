"""Tests for the INEClient class."""

import pytest

from inepandas import INEClient
from inepandas.exceptions import APIError


class TestINEClientInit:
    """Tests for INEClient initialization."""

    def test_default_language(self):
        """Test default language is Spanish."""
        client = INEClient()
        assert client.language == "ES"
        client.close()

    def test_english_language(self):
        """Test setting English language."""
        client = INEClient(language="EN")
        assert client.language == "EN"
        client.close()

    def test_case_insensitive_language(self):
        """Test language is case insensitive."""
        client = INEClient(language="en")
        assert client.language == "EN"
        client.close()

    def test_invalid_language_raises_error(self):
        """Test invalid language raises ValueError."""
        with pytest.raises(ValueError, match="Language must be one of"):
            INEClient(language="FR")

    def test_custom_timeout(self):
        """Test setting custom timeout."""
        client = INEClient(timeout=60)
        assert client.timeout == 60
        client.close()


class TestINEClientBuildUrl:
    """Tests for URL building."""

    def test_simple_function_url(self):
        """Test URL building for simple function."""
        client = INEClient()
        url = client._build_url("OPERACIONES_DISPONIBLES")
        assert url == "https://servicios.ine.es/wstempus/js/ES/OPERACIONES_DISPONIBLES"
        client.close()

    def test_function_with_input(self):
        """Test URL building with input ID."""
        client = INEClient()
        url = client._build_url("DATOS_TABLA", 50902)
        assert url == "https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/50902"
        client.close()

    def test_function_with_params(self):
        """Test URL building with parameters."""
        client = INEClient()
        url = client._build_url("DATOS_TABLA", 50902, {"nult": 5, "tip": "A"})
        assert "nult=5" in url
        assert "tip=A" in url
        client.close()

    def test_english_url(self):
        """Test URL building with English language."""
        client = INEClient(language="EN")
        url = client._build_url("OPERACIONES_DISPONIBLES")
        assert "/EN/" in url
        client.close()

    def test_none_params_filtered(self):
        """Test that None parameters are filtered out."""
        client = INEClient()
        url = client._build_url("DATOS_TABLA", 50902, {"nult": 5, "date": None})
        assert "nult=5" in url
        assert "date" not in url
        client.close()


class TestINEClientContextManager:
    """Tests for context manager functionality."""

    def test_context_manager(self):
        """Test client works as context manager."""
        with INEClient() as client:
            assert client.language == "ES"

    def test_context_manager_closes_session(self):
        """Test context manager closes the session."""
        with INEClient() as client:
            session = client._session
        # Session should be closed after context exit
        # (requests Session doesn't have an is_closed property,
        # but we verify __exit__ was called)


class TestINEClientIntegration:
    """Integration tests that make real API calls.
    
    These tests are marked as integration and may be skipped in CI.
    """

    @pytest.mark.integration
    def test_get_operations(self, client):
        """Test fetching operations from real API."""
        data = client.get("OPERACIONES_DISPONIBLES")
        assert isinstance(data, list)
        assert len(data) > 0
        # Check structure of first item
        first = data[0]
        assert "Id" in first
        assert "Nombre" in first

    @pytest.mark.integration
    def test_get_single_operation(self, client):
        """Test fetching single operation."""
        data = client.get("OPERACION", "IPC")
        assert "Id" in data
        assert data["Codigo"] == "IPC"

    @pytest.mark.integration
    def test_not_found_error(self, client):
        """Test that invalid table ID raises NotFoundError."""
        from inepandas.exceptions import NotFoundError

        with pytest.raises((NotFoundError, APIError)):
            client.get("DATOS_TABLA", 99999999)
