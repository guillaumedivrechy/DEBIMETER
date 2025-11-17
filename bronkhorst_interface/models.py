"""
Modèles de données pour l'interface Bronkhorst.

Ce module définit les structures de données utilisées pour représenter
les informations du débimètre, les configurations et les données de mesure.
L'utilisation de Pydantic assure la validation des données et la sérialisation.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, validator

from bronkhorst_interface.constants import (
    FlowUnit,
    TemperatureUnit,
    PressureUnit,
    FlowmeterStatus,
    DeviceDefaults,
)


class FlowmeterConfig(BaseModel):
    """
    Configuration de connexion pour le débimètre Bronkhorst.

    Cette classe encapsule tous les paramètres nécessaires pour
    établir une connexion avec le débimètre via le port série.

    Attributs:
        port: Port série (ex: '/dev/ttyUSB0' sous Linux, 'COM3' sous Windows)
        address: Adresse bus du débimètre (1-120)
        baudrate: Vitesse de communication en bauds
        timeout: Timeout de lecture en secondes
        write_timeout: Timeout d'écriture en secondes
        max_retries: Nombre maximum de tentatives en cas d'erreur

    Exemple:
        >>> config = FlowmeterConfig(port='/dev/ttyUSB0', address=3)
        >>> print(config.port)
        '/dev/ttyUSB0'
    """

    port: str = Field(
        ...,
        description="Port série de communication"
    )

    address: int = Field(
        default=DeviceDefaults.DEFAULT_ADDRESS,
        ge=DeviceDefaults.MIN_ADDRESS,
        le=DeviceDefaults.MAX_ADDRESS,
        description="Adresse bus du débimètre (1-120)"
    )

    baudrate: int = Field(
        default=38400,
        description="Vitesse de communication en bauds"
    )

    timeout: float = Field(
        default=1.0,
        gt=0,
        description="Timeout de lecture en secondes"
    )

    write_timeout: float = Field(
        default=1.0,
        gt=0,
        description="Timeout d'écriture en secondes"
    )

    max_retries: int = Field(
        default=3,
        ge=0,
        le=10,
        description="Nombre maximum de tentatives"
    )

    @validator('port')
    def validate_port(cls, v: str) -> str:
        """Valide que le port n'est pas vide."""
        if not v or not v.strip():
            raise ValueError("Le port série ne peut pas être vide")
        return v.strip()

    class Config:
        """Configuration Pydantic."""
        frozen = True  # Rend l'objet immutable


class DeviceInfo(BaseModel):
    """
    Informations d'identification du débimètre.

    Cette classe stocke les informations d'identification et de
    configuration récupérées depuis le débimètre.

    Attributs:
        serial_number: Numéro de série du débimètre
        model: Modèle du débimètre (ex: 'M15-AAD-HH-0-8')
        device_type: Type de périphérique
        fluid_name: Nom du fluide configuré
        capacity: Capacité maximale de mesure
        capacity_unit: Unité de la capacité
        firmware_version: Version du firmware (optionnel)

    Exemple:
        >>> info = DeviceInfo(
        ...     serial_number="M1234567",
        ...     model="M15-AAD-HH-0-8",
        ...     fluid_name="Air",
        ...     capacity=10.0,
        ...     capacity_unit=FlowUnit.L_PER_MIN
        ... )
    """

    serial_number: str = Field(
        ...,
        description="Numéro de série du débimètre"
    )

    model: str = Field(
        ...,
        description="Modèle du débimètre"
    )

    device_type: Optional[str] = Field(
        None,
        description="Type de périphérique"
    )

    fluid_name: str = Field(
        default="Air",
        description="Nom du fluide configuré"
    )

    capacity: float = Field(
        ...,
        gt=0,
        description="Capacité maximale de mesure"
    )

    capacity_unit: FlowUnit = Field(
        ...,
        description="Unité de la capacité"
    )

    firmware_version: Optional[str] = Field(
        None,
        description="Version du firmware"
    )

    class Config:
        """Configuration Pydantic."""
        use_enum_values = True


class FlowData(BaseModel):
    """
    Données de mesure du débit.

    Cette classe encapsule une mesure de débit avec son horodatage
    et les métadonnées associées.

    Attributs:
        flow: Valeur du débit mesuré
        unit: Unité de mesure du débit
        timestamp: Horodatage de la mesure
        setpoint: Consigne de débit (pour les contrôleurs)
        percentage: Pourcentage de la capacité maximale
        status: Statut du débimètre lors de la mesure

    Exemple:
        >>> data = FlowData(
        ...     flow=5.234,
        ...     unit=FlowUnit.L_PER_MIN,
        ...     percentage=52.34
        ... )
        >>> print(f"{data.flow} {data.unit}")
        5.234 l/min
    """

    flow: float = Field(
        ...,
        description="Débit mesuré"
    )

    unit: FlowUnit = Field(
        ...,
        description="Unité de mesure"
    )

    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Horodatage de la mesure"
    )

    setpoint: Optional[float] = Field(
        None,
        description="Consigne de débit (contrôleurs uniquement)"
    )

    percentage: Optional[float] = Field(
        None,
        ge=0,
        le=100,
        description="Pourcentage de la capacité"
    )

    status: FlowmeterStatus = Field(
        default=FlowmeterStatus.OK,
        description="Statut du débimètre"
    )

    def to_dict(self) -> dict:
        """
        Convertit les données en dictionnaire.

        Returns:
            Dictionnaire avec les données de mesure

        Exemple:
            >>> data = FlowData(flow=5.0, unit=FlowUnit.L_PER_MIN)
            >>> d = data.to_dict()
            >>> print(d['flow'])
            5.0
        """
        return {
            'flow': self.flow,
            'unit': self.unit.value,
            'timestamp': self.timestamp.isoformat(),
            'setpoint': self.setpoint,
            'percentage': self.percentage,
            'status': self.status.value,
        }

    class Config:
        """Configuration Pydantic."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class TemperatureData(BaseModel):
    """
    Données de mesure de température.

    Attributs:
        temperature: Valeur de la température
        unit: Unité de mesure
        timestamp: Horodatage de la mesure
    """

    temperature: float = Field(
        ...,
        description="Température mesurée"
    )

    unit: TemperatureUnit = Field(
        default=TemperatureUnit.CELSIUS,
        description="Unité de température"
    )

    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Horodatage de la mesure"
    )

    class Config:
        """Configuration Pydantic."""
        use_enum_values = True


class PressureData(BaseModel):
    """
    Données de mesure de pression.

    Attributs:
        pressure: Valeur de la pression
        unit: Unité de mesure
        timestamp: Horodatage de la mesure
    """

    pressure: float = Field(
        ...,
        description="Pression mesurée"
    )

    unit: PressureUnit = Field(
        default=PressureUnit.BAR,
        description="Unité de pression"
    )

    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Horodatage de la mesure"
    )

    class Config:
        """Configuration Pydantic."""
        use_enum_values = True


class MeasurementBatch(BaseModel):
    """
    Lot de mesures combinées (débit, température, pression).

    Cette classe permet de grouper plusieurs types de mesures
    effectuées au même instant.

    Attributs:
        flow_data: Données de débit
        temperature_data: Données de température (optionnel)
        pressure_data: Données de pression (optionnel)
        timestamp: Horodatage du lot

    Exemple:
        >>> batch = MeasurementBatch(
        ...     flow_data=FlowData(flow=5.0, unit=FlowUnit.L_PER_MIN),
        ...     temperature_data=TemperatureData(temperature=23.5, unit=TemperatureUnit.CELSIUS)
        ... )
    """

    flow_data: FlowData = Field(
        ...,
        description="Données de débit"
    )

    temperature_data: Optional[TemperatureData] = Field(
        None,
        description="Données de température"
    )

    pressure_data: Optional[PressureData] = Field(
        None,
        description="Données de pression"
    )

    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Horodatage du lot"
    )

    class Config:
        """Configuration Pydantic."""
        use_enum_values = True
