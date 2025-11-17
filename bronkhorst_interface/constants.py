"""
Constantes et énumérations pour l'interface Bronkhorst.

Ce module centralise toutes les constantes utilisées dans l'interface,
incluant les paramètres de communication, les codes de commandes ProPar,
et les unités de mesure.
"""

from enum import Enum, IntEnum


class FlowUnit(str, Enum):
    """
    Unités de mesure du débit supportées par le débimètre.

    Les débimètres Bronkhorst peuvent mesurer dans différentes unités
    selon la configuration et le type de fluide.
    """
    ML_PER_MIN = "ml/min"  # Millilitres par minute
    L_PER_MIN = "l/min"    # Litres par minute
    M3_PER_HOUR = "m³/h"   # Mètres cubes par heure
    SCCM = "sccm"          # Standard cubic centimeters per minute
    SLPM = "slpm"          # Standard liters per minute
    PERCENT = "%"          # Pourcentage de la plage


class TemperatureUnit(str, Enum):
    """Unités de température supportées."""
    CELSIUS = "°C"
    KELVIN = "K"
    FAHRENHEIT = "°F"


class PressureUnit(str, Enum):
    """Unités de pression supportées."""
    BAR = "bar"
    MBAR = "mbar"
    PA = "Pa"
    KPA = "kPa"
    PSI = "psi"


class FlowmeterStatus(IntEnum):
    """
    États possibles du débimètre.

    Ces valeurs correspondent aux codes de statut retournés
    par le débimètre selon le protocole ProPar.
    """
    OK = 0                 # Fonctionnement normal
    WARNING = 1            # Avertissement (fonctionnement possible)
    ERROR = 2              # Erreur (fonctionnement compromis)
    CRITICAL = 3           # Erreur critique (fonctionnement impossible)


class ProParParameter(IntEnum):
    """
    Codes des paramètres ProPar pour le débimètre Bronkhorst.

    Ces codes sont utilisés pour lire et écrire les différents
    paramètres du débimètre via le protocole ProPar.

    Référence: Document Bronkhorst 9.17.027 - RS232 interface with ProPar protocol
    """
    # Identification
    SERIAL_NUMBER = 113         # Numéro de série du débimètre
    MODEL_NUMBER = 114          # Numéro de modèle
    DEVICE_TYPE = 115           # Type de périphérique

    # Mesures
    MEASURE_FLOW = 205          # Débit mesuré (lecture)
    MEASURE_TEMPERATURE = 142   # Température mesurée (lecture)
    MEASURE_PRESSURE = 143      # Pression mesurée (lecture)

    # Setpoint (pour les contrôleurs)
    SETPOINT_FLOW = 206         # Consigne de débit (lecture/écriture)

    # Capacité et calibration
    CAPACITY_FLOW = 21          # Capacité maximale de débit
    CAPACITY_UNIT = 129         # Unité de la capacité
    FLUID_NAME = 71             # Nom du fluide

    # Statut
    STATUS = 4                  # Statut du débimètre
    COUNTER_VALUE = 205         # Valeur du compteur

    # Configuration
    BUS_ADDRESS = 2             # Adresse bus du débimètre
    CONTROL_MODE = 12           # Mode de contrôle


class CommunicationDefaults:
    """
    Paramètres par défaut pour la communication série.

    Ces valeurs correspondent à la configuration standard
    des débimètres Bronkhorst.

    Référence: Document Bronkhorst 9.17.027
    """
    BAUDRATE = 38400           # Vitesse de communication (bauds)
    BYTESIZE = 8               # Nombre de bits de données
    PARITY = 'N'               # Parité (N=None, E=Even, O=Odd)
    STOPBITS = 1               # Nombre de bits d'arrêt
    TIMEOUT = 1.0              # Timeout en secondes
    WRITE_TIMEOUT = 1.0        # Timeout d'écriture en secondes

    # Délais de communication
    RESPONSE_DELAY = 0.05      # Délai d'attente après envoi (secondes)
    RETRY_DELAY = 0.1          # Délai entre tentatives (secondes)
    MAX_RETRIES = 3            # Nombre maximum de tentatives


class DeviceDefaults:
    """
    Valeurs par défaut pour le débimètre.
    """
    DEFAULT_ADDRESS = 3        # Adresse bus par défaut
    MIN_ADDRESS = 1            # Adresse bus minimale
    MAX_ADDRESS = 120          # Adresse bus maximale

    # Plages de mesure typiques (à adapter selon le modèle)
    MIN_FLOW = 0.0             # Débit minimal
    MAX_FLOW = 100.0           # Débit maximal (dépend du modèle)

    # Précision
    FLOW_PRECISION = 3         # Nombre de décimales pour le débit


class LoggingConfig:
    """Configuration du système de logging."""
    DEFAULT_LEVEL = "INFO"
    FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

    # Noms des loggers
    LOGGER_NAME = "bronkhorst_interface"
    COMM_LOGGER_NAME = "bronkhorst_interface.communication"
    DATA_LOGGER_NAME = "bronkhorst_interface.data"
