"""
Tests pour les exceptions personnalisées.

Ces tests vérifient que les exceptions contiennent les bonnes informations
et héritent correctement.
"""

import pytest
from bronkhorst_interface.exceptions import (
    BronkhorstError,
    ConnectionError,
    CommunicationError,
    ConfigurationError,
    DataAcquisitionError,
)


class TestBronkhorstError:
    """Tests pour BronkhorstError."""

    def test_base_exception(self):
        """Test exception de base."""
        error = BronkhorstError("Test error")
        assert str(error) == "Test error"
        assert isinstance(error, Exception)


class TestConnectionError:
    """Tests pour ConnectionError."""

    def test_connection_error_basic(self):
        """Test erreur de connexion basique."""
        error = ConnectionError("Connection failed")
        assert "Connection failed" in str(error)
        assert isinstance(error, BronkhorstError)

    def test_connection_error_with_port(self):
        """Test erreur avec port."""
        error = ConnectionError(
            "Connection failed",
            port='/dev/ttyUSB0'
        )
        assert "Connection failed" in str(error)
        assert "/dev/ttyUSB0" in str(error)
        assert error.port == '/dev/ttyUSB0'

    def test_connection_error_with_address(self):
        """Test erreur avec adresse."""
        error = ConnectionError(
            "Connection failed",
            address=3
        )
        assert "Connection failed" in str(error)
        assert "3" in str(error)
        assert error.address == 3

    def test_connection_error_full(self):
        """Test erreur complète."""
        error = ConnectionError(
            "Connection failed",
            port='/dev/ttyUSB0',
            address=3
        )
        assert "Connection failed" in str(error)
        assert "/dev/ttyUSB0" in str(error)
        assert "3" in str(error)


class TestCommunicationError:
    """Tests pour CommunicationError."""

    def test_communication_error_basic(self):
        """Test erreur de communication basique."""
        error = CommunicationError("Timeout")
        assert "Timeout" in str(error)
        assert isinstance(error, BronkhorstError)

    def test_communication_error_with_command(self):
        """Test erreur avec commande."""
        error = CommunicationError(
            "Timeout",
            command='read_flow'
        )
        assert "Timeout" in str(error)
        assert "read_flow" in str(error)
        assert error.command == 'read_flow'


class TestConfigurationError:
    """Tests pour ConfigurationError."""

    def test_configuration_error_basic(self):
        """Test erreur de configuration basique."""
        error = ConfigurationError("Invalid parameter")
        assert "Invalid parameter" in str(error)
        assert isinstance(error, BronkhorstError)

    def test_configuration_error_with_parameter(self):
        """Test erreur avec paramètre."""
        error = ConfigurationError(
            "Invalid value",
            parameter='setpoint'
        )
        assert "Invalid value" in str(error)
        assert "setpoint" in str(error)
        assert error.parameter == 'setpoint'

    def test_configuration_error_with_value(self):
        """Test erreur avec valeur."""
        error = ConfigurationError(
            "Out of range",
            parameter='setpoint',
            value=150.0
        )
        assert "Out of range" in str(error)
        assert "setpoint" in str(error)
        assert "150.0" in str(error)
        assert error.value == 150.0


class TestDataAcquisitionError:
    """Tests pour DataAcquisitionError."""

    def test_data_acquisition_error_basic(self):
        """Test erreur d'acquisition basique."""
        error = DataAcquisitionError("Failed to read")
        assert "Failed to read" in str(error)
        assert isinstance(error, BronkhorstError)

    def test_data_acquisition_error_with_type(self):
        """Test erreur avec type de donnée."""
        error = DataAcquisitionError(
            "Failed to read",
            data_type='flow'
        )
        assert "Failed to read" in str(error)
        assert "flow" in str(error)
        assert error.data_type == 'flow'
