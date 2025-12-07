"""Pytest configuration and fixtures for inepandas tests."""

import pytest

from inepandas import INEClient


@pytest.fixture
def client():
    """Create an INEClient instance for testing."""
    with INEClient() as client:
        yield client


@pytest.fixture
def client_en():
    """Create an INEClient instance with English language."""
    with INEClient(language="EN") as client:
        yield client


# Sample data for mocking API responses
@pytest.fixture
def sample_operations_response():
    """Sample response from OPERACIONES_DISPONIBLES endpoint."""
    return [
        {
            "Id": 25,
            "Cod_IOE": "30138",
            "Nombre": "Índice de Precios de Consumo (IPC)",
            "Codigo": "IPC",
        },
        {
            "Id": 4,
            "Cod_IOE": "30147",
            "Nombre": "Estadística de Efectos de Comercio Impagados",
            "Codigo": "EI",
        },
    ]


@pytest.fixture
def sample_series_data_response():
    """Sample response from DATOS_SERIE endpoint."""
    return {
        "COD": "IPC251856",
        "Nombre": "Total Nacional. Índice general. Variación anual.",
        "FK_Unidad": 135,
        "FK_Escala": 1,
        "Data": [
            {
                "Fecha": 1719788400000,
                "FK_TipoDato": 1,
                "FK_Periodo": 7,
                "Anyo": 2024,
                "Valor": 2.8,
                "Secreto": False,
            },
            {
                "Fecha": 1717110000000,
                "FK_TipoDato": 1,
                "FK_Periodo": 6,
                "Anyo": 2024,
                "Valor": 3.4,
                "Secreto": False,
            },
        ],
    }


@pytest.fixture
def sample_table_data_response():
    """Sample response from DATOS_TABLA endpoint."""
    return [
        {
            "COD": "IPC251852",
            "Nombre": "Total Nacional. Índice general. Índice.",
            "Data": [
                {
                    "Fecha": 1719788400000,
                    "FK_TipoDato": 1,
                    "FK_Periodo": 7,
                    "Anyo": 2024,
                    "Valor": 116.5,
                    "Secreto": False,
                },
            ],
        },
        {
            "COD": "IPC251855",
            "Nombre": "Total Nacional. Índice general. Variación mensual.",
            "Data": [
                {
                    "Fecha": 1719788400000,
                    "FK_TipoDato": 1,
                    "FK_Periodo": 7,
                    "Anyo": 2024,
                    "Valor": 0.5,
                    "Secreto": False,
                },
            ],
        },
    ]
