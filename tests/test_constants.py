"""
Tests pour les constantes et énumérations.

Ces tests vérifient que les constantes et énumérations sont correctement définies.
"""

from bronkhorst_interface.constants import (
    FlowUnit,
    TemperatureUnit,
    PressureUnit,
    FlowmeterStatus,
    ProParParameter,
    CommunicationDefaults,
    DeviceDefaults,
)


class TestEnums:
    """Tests pour les énumérations."""

    def test_flow_unit_values(self):
        """Test valeurs des unités de débit."""
        assert FlowUnit.ML_PER_MIN.value == "ml/min"
        assert FlowUnit.L_PER_MIN.value == "l/min"
        assert FlowUnit.M3_PER_HOUR.value == "m³/h"
        assert FlowUnit.SCCM.value == "sccm"
        assert FlowUnit.SLPM.value == "slpm"
        assert FlowUnit.PERCENT.value == "%"

    def test_temperature_unit_values(self):
        """Test valeurs des unités de température."""
        assert TemperatureUnit.CELSIUS.value == "°C"
        assert TemperatureUnit.KELVIN.value == "K"
        assert TemperatureUnit.FAHRENHEIT.value == "°F"

    def test_pressure_unit_values(self):
        """Test valeurs des unités de pression."""
        assert PressureUnit.BAR.value == "bar"
        assert PressureUnit.MBAR.value == "mbar"
        assert PressureUnit.PA.value == "Pa"
        assert PressureUnit.KPA.value == "kPa"
        assert PressureUnit.PSI.value == "psi"

    def test_flowmeter_status_values(self):
        """Test valeurs des statuts."""
        assert FlowmeterStatus.OK == 0
        assert FlowmeterStatus.WARNING == 1
        assert FlowmeterStatus.ERROR == 2
        assert FlowmeterStatus.CRITICAL == 3


class TestProParParameter:
    """Tests pour les paramètres ProPar."""

    def test_parameter_codes_exist(self):
        """Test que les codes de paramètres existent."""
        # Vérification de quelques paramètres clés
        assert isinstance(ProParParameter.SERIAL_NUMBER, int)
        assert isinstance(ProParParameter.MODEL_NUMBER, int)
        assert isinstance(ProParParameter.MEASURE_FLOW, int)
        assert isinstance(ProParParameter.SETPOINT_FLOW, int)
        assert isinstance(ProParParameter.CAPACITY_FLOW, int)

    def test_parameter_values(self):
        """Test valeurs spécifiques des paramètres."""
        assert ProParParameter.SERIAL_NUMBER == 113
        assert ProParParameter.MODEL_NUMBER == 114
        assert ProParParameter.MEASURE_FLOW == 205


class TestCommunicationDefaults:
    """Tests pour les valeurs par défaut de communication."""

    def test_default_values(self):
        """Test valeurs par défaut de communication."""
        assert CommunicationDefaults.BAUDRATE == 38400
        assert CommunicationDefaults.BYTESIZE == 8
        assert CommunicationDefaults.PARITY == 'N'
        assert CommunicationDefaults.STOPBITS == 1
        assert CommunicationDefaults.TIMEOUT == 1.0
        assert CommunicationDefaults.MAX_RETRIES == 3

    def test_retry_parameters(self):
        """Test paramètres de retry."""
        assert CommunicationDefaults.RESPONSE_DELAY > 0
        assert CommunicationDefaults.RETRY_DELAY > 0
        assert CommunicationDefaults.MAX_RETRIES >= 0


class TestDeviceDefaults:
    """Tests pour les valeurs par défaut du débimètre."""

    def test_address_defaults(self):
        """Test valeurs par défaut des adresses."""
        assert DeviceDefaults.DEFAULT_ADDRESS == 3
        assert DeviceDefaults.MIN_ADDRESS == 1
        assert DeviceDefaults.MAX_ADDRESS == 120
        assert DeviceDefaults.MIN_ADDRESS < DeviceDefaults.DEFAULT_ADDRESS < DeviceDefaults.MAX_ADDRESS

    def test_flow_defaults(self):
        """Test valeurs par défaut du débit."""
        assert DeviceDefaults.MIN_FLOW == 0.0
        assert DeviceDefaults.MAX_FLOW > DeviceDefaults.MIN_FLOW
        assert DeviceDefaults.FLOW_PRECISION >= 0
