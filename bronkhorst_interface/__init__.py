"""
Interface Python pour le débimètre Bronkhorst M15-AAD-HH-0-8.

Ce package fournit une interface complète pour contrôler et acquérir des données
depuis les débimètres Bronkhorst utilisant le protocole ProPar.

Exemples d'utilisation:
    >>> from bronkhorst_interface import BronkhorstFlowmeter
    >>> flowmeter = BronkhorstFlowmeter(port='/dev/ttyUSB0', address=3)
    >>> flowmeter.connect()
    >>> flow_data = flowmeter.read_flow()
    >>> print(f"Débit: {flow_data.flow} {flow_data.unit}")
    >>> flowmeter.disconnect()
"""

from bronkhorst_interface.flowmeter import BronkhorstFlowmeter
from bronkhorst_interface.models import FlowData, DeviceInfo, FlowmeterConfig
from bronkhorst_interface.constants import DDEParameter, FlowUnit
from bronkhorst_interface.exceptions import (
    BronkhorstError,
    ConnectionError,
    CommunicationError,
    ConfigurationError,
)

__version__ = "1.0.0"
__author__ = "DEBIMETER Project"

__all__ = [
    "BronkhorstFlowmeter",
    "FlowData",
    "DeviceInfo",
    "FlowmeterConfig",
    "DDEParameter",
    "FlowUnit",
    "BronkhorstError",
    "ConnectionError",
    "CommunicationError",
    "ConfigurationError",
]
