"""
Tests pour les modèles de données.

Ces tests vérifient que les modèles Pydantic fonctionnent correctement
et que les validations sont appliquées.
"""

import pytest
from datetime import datetime
from bronkhorst_interface.models import (
    FlowmeterConfig,
    DeviceInfo,
    FlowData,
    TemperatureData,
    PressureData,
    MeasurementBatch,
)
from bronkhorst_interface.constants import (
    FlowUnit,
    TemperatureUnit,
    PressureUnit,
    FlowmeterStatus,
)


class TestFlowmeterConfig:
    """Tests pour FlowmeterConfig."""

    def test_config_creation_valid(self):
        """Test création d'une configuration valide."""
        config = FlowmeterConfig(
            port='/dev/ttyUSB0',
            address=3,
            baudrate=38400
        )
        assert config.port == '/dev/ttyUSB0'
        assert config.address == 3
        assert config.baudrate == 38400

    def test_config_default_values(self):
        """Test des valeurs par défaut."""
        config = FlowmeterConfig(port='/dev/ttyUSB0')
        assert config.address == 3
        assert config.baudrate == 38400
        assert config.timeout == 1.0
        assert config.max_retries == 3

    def test_config_invalid_address(self):
        """Test validation adresse invalide."""
        with pytest.raises(ValueError):
            FlowmeterConfig(port='/dev/ttyUSB0', address=0)

        with pytest.raises(ValueError):
            FlowmeterConfig(port='/dev/ttyUSB0', address=121)

    def test_config_empty_port(self):
        """Test validation port vide."""
        with pytest.raises(ValueError):
            FlowmeterConfig(port='')

        with pytest.raises(ValueError):
            FlowmeterConfig(port='   ')

    def test_config_immutable(self):
        """Test que la configuration est immutable."""
        config = FlowmeterConfig(port='/dev/ttyUSB0')
        with pytest.raises(Exception):  # Pydantic raises ValidationError
            config.port = '/dev/ttyUSB1'


class TestDeviceInfo:
    """Tests pour DeviceInfo."""

    def test_device_info_creation(self):
        """Test création des informations du débimètre."""
        info = DeviceInfo(
            serial_number='M1234567',
            model='M15-AAD-HH-0-8',
            fluid_name='Air',
            capacity=10.0,
            capacity_unit=FlowUnit.L_PER_MIN
        )
        assert info.serial_number == 'M1234567'
        assert info.model == 'M15-AAD-HH-0-8'
        assert info.fluid_name == 'Air'
        assert info.capacity == 10.0
        assert info.capacity_unit == FlowUnit.L_PER_MIN

    def test_device_info_invalid_capacity(self):
        """Test validation capacité négative."""
        with pytest.raises(ValueError):
            DeviceInfo(
                serial_number='M1234567',
                model='M15-AAD-HH-0-8',
                capacity=-5.0,
                capacity_unit=FlowUnit.L_PER_MIN
            )


class TestFlowData:
    """Tests pour FlowData."""

    def test_flow_data_creation(self):
        """Test création des données de débit."""
        data = FlowData(
            flow=5.234,
            unit=FlowUnit.L_PER_MIN,
            percentage=52.34
        )
        assert data.flow == 5.234
        assert data.unit == FlowUnit.L_PER_MIN
        assert data.percentage == 52.34
        assert data.status == FlowmeterStatus.OK
        assert isinstance(data.timestamp, datetime)

    def test_flow_data_with_setpoint(self):
        """Test données avec setpoint."""
        data = FlowData(
            flow=5.0,
            unit=FlowUnit.L_PER_MIN,
            setpoint=50.0
        )
        assert data.setpoint == 50.0

    def test_flow_data_invalid_percentage(self):
        """Test validation pourcentage invalide."""
        with pytest.raises(ValueError):
            FlowData(
                flow=5.0,
                unit=FlowUnit.L_PER_MIN,
                percentage=150.0  # > 100
            )

        with pytest.raises(ValueError):
            FlowData(
                flow=5.0,
                unit=FlowUnit.L_PER_MIN,
                percentage=-10.0  # < 0
            )

    def test_flow_data_to_dict(self):
        """Test conversion en dictionnaire."""
        data = FlowData(
            flow=5.234,
            unit=FlowUnit.L_PER_MIN,
            percentage=52.34
        )
        d = data.to_dict()
        assert d['flow'] == 5.234
        assert d['unit'] == 'l/min'
        assert d['percentage'] == 52.34
        assert 'timestamp' in d


class TestTemperatureData:
    """Tests pour TemperatureData."""

    def test_temperature_data_creation(self):
        """Test création des données de température."""
        data = TemperatureData(
            temperature=23.5,
            unit=TemperatureUnit.CELSIUS
        )
        assert data.temperature == 23.5
        assert data.unit == TemperatureUnit.CELSIUS

    def test_temperature_data_default_unit(self):
        """Test unité par défaut."""
        data = TemperatureData(temperature=25.0)
        assert data.unit == TemperatureUnit.CELSIUS


class TestPressureData:
    """Tests pour PressureData."""

    def test_pressure_data_creation(self):
        """Test création des données de pression."""
        data = PressureData(
            pressure=1.013,
            unit=PressureUnit.BAR
        )
        assert data.pressure == 1.013
        assert data.unit == PressureUnit.BAR

    def test_pressure_data_default_unit(self):
        """Test unité par défaut."""
        data = PressureData(pressure=1.0)
        assert data.unit == PressureUnit.BAR


class TestMeasurementBatch:
    """Tests pour MeasurementBatch."""

    def test_batch_creation(self):
        """Test création d'un lot de mesures."""
        flow_data = FlowData(flow=5.0, unit=FlowUnit.L_PER_MIN)
        temp_data = TemperatureData(temperature=23.5)
        pressure_data = PressureData(pressure=1.013)

        batch = MeasurementBatch(
            flow_data=flow_data,
            temperature_data=temp_data,
            pressure_data=pressure_data
        )

        assert batch.flow_data == flow_data
        assert batch.temperature_data == temp_data
        assert batch.pressure_data == pressure_data
        assert isinstance(batch.timestamp, datetime)

    def test_batch_optional_fields(self):
        """Test champs optionnels."""
        flow_data = FlowData(flow=5.0, unit=FlowUnit.L_PER_MIN)

        batch = MeasurementBatch(flow_data=flow_data)

        assert batch.flow_data == flow_data
        assert batch.temperature_data is None
        assert batch.pressure_data is None
