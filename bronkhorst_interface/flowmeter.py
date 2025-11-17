"""
Classe principale pour l'interface avec le débimètre Bronkhorst.

Ce module fournit la classe BronkhorstFlowmeter qui encapsule toutes
les fonctionnalités de communication, contrôle et acquisition de données
pour les débimètres Bronkhorst de la série M15.
"""

import logging
import time
from typing import Optional, List
from contextlib import contextmanager

try:
    from propar import instrument
except ImportError:
    instrument = None  # Sera géré dans __init__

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
    DDEParameter,
    DeviceDefaults,
    CommunicationDefaults,
    LoggingConfig,
)
from bronkhorst_interface.exceptions import (
    BronkhorstError,
    ConnectionError,
    CommunicationError,
    ConfigurationError,
    DataAcquisitionError,
)


class BronkhorstFlowmeter:
    """
    Interface principale pour contrôler le débimètre Bronkhorst M15-AAD-HH-0-8.

    Cette classe fournit une interface haut niveau pour:
    - Se connecter au débimètre via RS232/RS485
    - Lire les mesures de débit, température et pression
    - Contrôler le setpoint (pour les contrôleurs)
    - Gérer la configuration du débimètre
    - Acquérir des données en continu

    Le débimètre utilise le protocole ProPar de Bronkhorst pour la communication.

    Attributs:
        config: Configuration de connexion
        is_connected: État de la connexion
        device_info: Informations sur le débimètre (après connexion)

    Exemple d'utilisation:
        >>> config = FlowmeterConfig(port='/dev/ttyUSB0', address=3)
        >>> flowmeter = BronkhorstFlowmeter(config)
        >>> flowmeter.connect()
        >>> flow_data = flowmeter.read_flow()
        >>> print(f"Débit: {flow_data.flow} {flow_data.unit}")
        >>> flowmeter.disconnect()

    Utilisation avec context manager:
        >>> with BronkhorstFlowmeter(config) as flowmeter:
        ...     flow_data = flowmeter.read_flow()
        ...     print(f"Débit: {flow_data.flow}")
    """

    def __init__(self, config: FlowmeterConfig) -> None:
        """
        Initialise l'interface du débimètre.

        Args:
            config: Configuration de connexion

        Raises:
            ConfigurationError: Si la configuration est invalide
            ImportError: Si la bibliothèque bronkhorst-propar n'est pas installée
        """
        if instrument is None:
            raise ImportError(
                "La bibliothèque 'bronkhorst-propar' n'est pas installée. "
                "Installez-la avec: pip install bronkhorst-propar"
            )

        self.config = config
        self._instrument: Optional[instrument] = None
        self._is_connected = False
        self._device_info: Optional[DeviceInfo] = None

        # Configuration du logging
        self._logger = logging.getLogger(LoggingConfig.LOGGER_NAME)
        if not self._logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                LoggingConfig.FORMAT,
                datefmt=LoggingConfig.DATE_FORMAT
            )
            handler.setFormatter(formatter)
            self._logger.addHandler(handler)
            self._logger.setLevel(logging.INFO)

        self._logger.info(
            f"Interface Bronkhorst initialisée - Port: {config.port}, Adresse: {config.address}"
        )

    @property
    def is_connected(self) -> bool:
        """
        Vérifie si le débimètre est connecté.

        Returns:
            True si connecté, False sinon
        """
        return self._is_connected and self._instrument is not None

    @property
    def device_info(self) -> Optional[DeviceInfo]:
        """
        Retourne les informations du débimètre.

        Returns:
            Informations du débimètre ou None si non connecté
        """
        return self._device_info

    def connect(self) -> None:
        """
        Établit la connexion avec le débimètre.

        Cette méthode:
        1. Ouvre le port série
        2. Initialise la communication ProPar
        3. Vérifie la présence du débimètre
        4. Récupère les informations d'identification

        Raises:
            ConnectionError: Si la connexion échoue
            CommunicationError: Si la communication initiale échoue

        Exemple:
            >>> flowmeter = BronkhorstFlowmeter(config)
            >>> flowmeter.connect()
            >>> print(flowmeter.device_info.model)
            'M15-AAD-HH-0-8'
        """
        if self.is_connected:
            self._logger.warning("Débimètre déjà connecté")
            return

        try:
            self._logger.info(f"Connexion au port {self.config.port}...")

            # Création de l'instance de l'instrument
            self._instrument = instrument(
                self.config.port,
                self.config.address
            )

            # Test de communication
            self._verify_connection()

            # Récupération des informations du débimètre
            self._device_info = self._read_device_info()

            self._is_connected = True
            self._logger.info(
                f"Connexion réussie - Modèle: {self._device_info.model}, "
                f"S/N: {self._device_info.serial_number}"
            )

        except Exception as e:
            self._instrument = None
            self._is_connected = False
            raise ConnectionError(
                f"Échec de la connexion au débimètre: {str(e)}",
                port=self.config.port,
                address=self.config.address
            ) from e

    def disconnect(self) -> None:
        """
        Ferme la connexion avec le débimètre.

        Cette méthode libère proprement les ressources et ferme le port série.

        Exemple:
            >>> flowmeter.disconnect()
        """
        if not self.is_connected:
            self._logger.warning("Débimètre déjà déconnecté")
            return

        try:
            if self._instrument:
                # La bibliothèque propar ne fournit pas de méthode close explicite
                # Le port série est fermé automatiquement
                self._instrument = None

            self._is_connected = False
            self._logger.info("Déconnexion réussie")

        except Exception as e:
            self._logger.error(f"Erreur lors de la déconnexion: {e}")
            raise

    def read_flow(self) -> FlowData:
        """
        Lit la mesure de débit actuelle.

        Returns:
            Données de débit avec horodatage

        Raises:
            ConnectionError: Si non connecté
            DataAcquisitionError: Si la lecture échoue

        Exemple:
            >>> flow_data = flowmeter.read_flow()
            >>> print(f"Débit: {flow_data.flow:.3f} {flow_data.unit}")
            Débit: 5.234 l/min
        """
        self._ensure_connected()

        try:
            # Lecture du débit mesuré (échelle Bronkhorst: 0-32000 = 0-100%)
            # Référence: Code fournisseur, propriété measure
            flow_raw = self._instrument.readParameter(DDEParameter.MEASURE)

            if flow_raw is None:
                raise DataAcquisitionError("Aucune donnée reçue du débimètre", data_type='flow')

            # Conversion 0-32000 -> pourcentage
            flow_percentage = (flow_raw / DeviceDefaults.BRONKHORST_SCALE_MAX) * 100.0

            # Conversion en valeur absolue
            flow_value = (flow_percentage / 100.0) * self._device_info.capacity

            # Lecture du setpoint si disponible
            setpoint_raw = None
            setpoint_percentage = None
            try:
                setpoint_raw = self._instrument.readParameter(DDEParameter.SETPOINT)
                if setpoint_raw is not None:
                    setpoint_percentage = (setpoint_raw / DeviceDefaults.BRONKHORST_SCALE_MAX) * 100.0
            except Exception:
                # Le setpoint n'est pas disponible sur les débimètres (seulement contrôleurs)
                pass

            # Lecture du statut
            status = self._read_status()

            flow_data = FlowData(
                flow=flow_value,
                unit=self._device_info.capacity_unit,
                percentage=flow_percentage,
                setpoint=setpoint_percentage,
                status=status
            )

            self._logger.debug(
                f"Débit lu: {flow_value:.3f} {self._device_info.capacity_unit.value} "
                f"({flow_percentage:.2f}% | raw: {flow_raw}/32000)"
            )

            return flow_data

        except DataAcquisitionError:
            raise
        except Exception as e:
            raise DataAcquisitionError(
                f"Erreur lors de la lecture du débit: {str(e)}",
                data_type='flow'
            ) from e

    def read_temperature(self) -> TemperatureData:
        """
        Lit la mesure de température actuelle.

        Returns:
            Données de température avec horodatage

        Raises:
            ConnectionError: Si non connecté
            DataAcquisitionError: Si la lecture échoue

        Exemple:
            >>> temp_data = flowmeter.read_temperature()
            >>> print(f"Température: {temp_data.temperature:.1f} {temp_data.unit}")
            Température: 23.5 °C
        """
        self._ensure_connected()

        try:
            temperature = self._instrument.readParameter(DDEParameter.TEMPERATURE)

            if temperature is None:
                raise DataAcquisitionError("Aucune donnée de température reçue", data_type='temperature')

            temp_data = TemperatureData(
                temperature=float(temperature),
                unit=TemperatureUnit.CELSIUS
            )

            self._logger.debug(f"Température lue: {temperature:.1f} °C")

            return temp_data

        except DataAcquisitionError:
            raise
        except Exception as e:
            raise DataAcquisitionError(
                f"Erreur lors de la lecture de la température: {str(e)}",
                data_type='temperature'
            ) from e

    def read_pressure(self) -> PressureData:
        """
        Lit la mesure de pression actuelle.

        Returns:
            Données de pression avec horodatage

        Raises:
            ConnectionError: Si non connecté
            DataAcquisitionError: Si la lecture échoue

        Exemple:
            >>> pressure_data = flowmeter.read_pressure()
            >>> print(f"Pression: {pressure_data.pressure:.2f} {pressure_data.unit}")
            Pression: 1.013 bar
        """
        self._ensure_connected()

        try:
            pressure = self._instrument.readParameter(DDEParameter.PRESSURE)

            if pressure is None:
                raise DataAcquisitionError("Aucune donnée de pression reçue", data_type='pressure')

            pressure_data = PressureData(
                pressure=float(pressure),
                unit=PressureUnit.BAR
            )

            self._logger.debug(f"Pression lue: {pressure:.2f} bar")

            return pressure_data

        except DataAcquisitionError:
            raise
        except Exception as e:
            raise DataAcquisitionError(
                f"Erreur lors de la lecture de la pression: {str(e)}",
                data_type='pressure'
            ) from e

    def read_all(self) -> MeasurementBatch:
        """
        Lit toutes les mesures disponibles (débit, température, pression).

        Returns:
            Lot de mesures combinées

        Raises:
            ConnectionError: Si non connecté
            DataAcquisitionError: Si une lecture échoue

        Exemple:
            >>> batch = flowmeter.read_all()
            >>> print(f"Débit: {batch.flow_data.flow:.3f}")
            >>> print(f"Température: {batch.temperature_data.temperature:.1f}")
        """
        self._ensure_connected()

        flow_data = self.read_flow()

        temperature_data = None
        try:
            temperature_data = self.read_temperature()
        except Exception as e:
            self._logger.warning(f"Température non disponible: {e}")

        pressure_data = None
        try:
            pressure_data = self.read_pressure()
        except Exception as e:
            self._logger.warning(f"Pression non disponible: {e}")

        return MeasurementBatch(
            flow_data=flow_data,
            temperature_data=temperature_data,
            pressure_data=pressure_data
        )

    def set_flow_setpoint(self, setpoint: float) -> None:
        """
        Définit la consigne de débit (uniquement pour les contrôleurs).

        Args:
            setpoint: Consigne de débit (dans l'unité de capacité)

        Raises:
            ConnectionError: Si non connecté
            ConfigurationError: Si la consigne est invalide
            CommunicationError: Si l'écriture échoue

        Note:
            Cette fonction n'est applicable que pour les contrôleurs de débit,
            pas pour les débimètres simples.

        Exemple:
            >>> flowmeter.set_flow_setpoint(5.0)  # Définit 5.0 l/min
        """
        self._ensure_connected()

        if setpoint < 0 or setpoint > self._device_info.capacity:
            raise ConfigurationError(
                f"Consigne hors limites",
                parameter="setpoint",
                value=setpoint
            )

        try:
            # Conversion en pourcentage
            setpoint_percentage = (setpoint / self._device_info.capacity) * 100.0

            # Conversion en échelle Bronkhorst (0-32000)
            # Référence: Code fournisseur, propriété setpoint
            setpoint_raw = int((setpoint_percentage / 100.0) * DeviceDefaults.BRONKHORST_SCALE_MAX)

            # Écriture du setpoint
            success = self._instrument.writeParameter(DDEParameter.SETPOINT, setpoint_raw)

            if not success:
                raise CommunicationError("Échec de l'écriture du setpoint", command="set_setpoint")

            self._logger.info(
                f"Consigne définie: {setpoint:.3f} {self._device_info.capacity_unit.value} "
                f"({setpoint_percentage:.2f}% | raw: {setpoint_raw}/32000)"
            )

        except CommunicationError:
            raise
        except Exception as e:
            raise CommunicationError(
                f"Erreur lors de la définition de la consigne: {str(e)}",
                command="set_setpoint"
            ) from e

    def acquire_continuous(
        self,
        duration: float,
        sample_rate: float = 1.0
    ) -> List[FlowData]:
        """
        Acquiert des données en continu pendant une durée spécifiée.

        Args:
            duration: Durée d'acquisition en secondes
            sample_rate: Taux d'échantillonnage en Hz (échantillons par seconde)

        Returns:
            Liste des mesures de débit

        Raises:
            ConnectionError: Si non connecté
            ConfigurationError: Si les paramètres sont invalides

        Exemple:
            >>> # Acquisition pendant 10 secondes à 2 Hz
            >>> data_list = flowmeter.acquire_continuous(duration=10.0, sample_rate=2.0)
            >>> print(f"Nombre d'échantillons: {len(data_list)}")
            Nombre d'échantillons: 20
        """
        self._ensure_connected()

        if duration <= 0:
            raise ConfigurationError(
                "La durée doit être positive",
                parameter="duration",
                value=duration
            )

        if sample_rate <= 0 or sample_rate > 1000:
            raise ConfigurationError(
                "Le taux d'échantillonnage doit être entre 0 et 1000 Hz",
                parameter="sample_rate",
                value=sample_rate
            )

        interval = 1.0 / sample_rate
        measurements: List[FlowData] = []
        start_time = time.time()

        self._logger.info(
            f"Début acquisition: durée={duration}s, taux={sample_rate}Hz"
        )

        try:
            while (time.time() - start_time) < duration:
                measurement_start = time.time()

                flow_data = self.read_flow()
                measurements.append(flow_data)

                # Calcul du temps d'attente pour respecter le taux d'échantillonnage
                elapsed = time.time() - measurement_start
                sleep_time = max(0, interval - elapsed)

                if sleep_time > 0:
                    time.sleep(sleep_time)

            self._logger.info(
                f"Acquisition terminée: {len(measurements)} échantillons collectés"
            )

            return measurements

        except KeyboardInterrupt:
            self._logger.info(
                f"Acquisition interrompue: {len(measurements)} échantillons collectés"
            )
            return measurements

    # Méthodes privées

    def _ensure_connected(self) -> None:
        """
        Vérifie que le débimètre est connecté.

        Raises:
            ConnectionError: Si non connecté
        """
        if not self.is_connected:
            raise ConnectionError(
                "Débimètre non connecté. Appelez connect() d'abord.",
                port=self.config.port,
                address=self.config.address
            )

    def _verify_connection(self) -> None:
        """
        Vérifie la connexion en lisant un paramètre simple.

        Raises:
            CommunicationError: Si la vérification échoue
        """
        try:
            # Tentative de lecture de l'ID (paramètre DDE 1 du code fournisseur)
            # Référence: propriété id dans le code fournisseur
            device_id = self._instrument.readParameter(1)
            if device_id is None:
                raise CommunicationError("Aucune réponse du débimètre")
        except CommunicationError:
            raise
        except Exception as e:
            raise CommunicationError(
                f"Impossible de communiquer avec le débimètre: {str(e)}"
            ) from e

    def _read_device_info(self) -> DeviceInfo:
        """
        Lit les informations d'identification du débimètre.

        Returns:
            Informations du débimètre

        Raises:
            CommunicationError: Si la lecture échoue
        """
        try:
            # Utilisation des paramètres DDE du code fournisseur
            serial_number = str(self._instrument.readParameter(DDEParameter.SERIAL_NUMBER) or "Unknown")
            model = str(self._instrument.readParameter(DDEParameter.MODEL_NUMBER) or "M15-AAD-HH-0-8")
            fluid_name = str(self._instrument.readParameter(DDEParameter.FLUID_NAME) or "Air")
            capacity = float(self._instrument.readParameter(DDEParameter.CAPACITY) or 10.0)

            # Détermination de l'unité (simplifié - à adapter selon le débimètre)
            # Pour le M15-AAD-HH-0-8, typiquement en litres/minute
            unit = FlowUnit.L_PER_MIN

            device_info = DeviceInfo(
                serial_number=serial_number,
                model=model,
                fluid_name=fluid_name,
                capacity=capacity,
                capacity_unit=unit
            )

            return device_info

        except Exception as e:
            raise CommunicationError(
                f"Erreur lors de la lecture des informations: {str(e)}"
            ) from e

    def _read_parameter(self, parameter: ProParParameter) -> float:
        """
        Lit un paramètre du débimètre.

        Args:
            parameter: Code du paramètre ProPar

        Returns:
            Valeur du paramètre

        Raises:
            CommunicationError: Si la lecture échoue
        """
        for attempt in range(self.config.max_retries):
            try:
                value = self._instrument.read(parameter)
                return float(value)
            except Exception as e:
                if attempt == self.config.max_retries - 1:
                    raise CommunicationError(
                        f"Échec de lecture du paramètre {parameter}: {str(e)}"
                    ) from e
                time.sleep(CommunicationDefaults.RETRY_DELAY)

    def _write_parameter(self, parameter: ProParParameter, value: float) -> None:
        """
        Écrit un paramètre sur le débimètre.

        Args:
            parameter: Code du paramètre ProPar
            value: Valeur à écrire

        Raises:
            CommunicationError: Si l'écriture échoue
        """
        for attempt in range(self.config.max_retries):
            try:
                self._instrument.write(parameter, value)
                return
            except Exception as e:
                if attempt == self.config.max_retries - 1:
                    raise CommunicationError(
                        f"Échec d'écriture du paramètre {parameter}: {str(e)}"
                    ) from e
                time.sleep(CommunicationDefaults.RETRY_DELAY)

    def _read_status(self) -> FlowmeterStatus:
        """
        Lit le statut du débimètre.

        Returns:
            Statut du débimètre

        Raises:
            CommunicationError: Si la lecture échoue
        """
        try:
            status_value = self._instrument.readParameter(DDEParameter.STATUS)
            if status_value is not None:
                return FlowmeterStatus(int(status_value))
            return FlowmeterStatus.OK
        except (ValueError, KeyError):
            # Si le statut est inconnu, retourner OK par défaut
            return FlowmeterStatus.OK

    # Context manager support

    def __enter__(self) -> 'BronkhorstFlowmeter':
        """
        Permet l'utilisation avec 'with'.

        Returns:
            Instance du débimètre connecté

        Exemple:
            >>> with BronkhorstFlowmeter(config) as flowmeter:
            ...     data = flowmeter.read_flow()
        """
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """
        Ferme automatiquement la connexion à la sortie du bloc 'with'.
        """
        self.disconnect()

    def __repr__(self) -> str:
        """Représentation en chaîne de l'objet."""
        status = "connecté" if self.is_connected else "déconnecté"
        return (
            f"BronkhorstFlowmeter(port={self.config.port}, "
            f"address={self.config.address}, status={status})"
        )
