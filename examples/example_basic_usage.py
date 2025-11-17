#!/usr/bin/env python3
"""
Exemple d'utilisation basique de l'interface Bronkhorst.

Ce script démontre comment:
- Se connecter au débimètre
- Lire une mesure de débit
- Afficher les informations du débimètre
- Se déconnecter proprement
"""

import sys
import logging
from bronkhorst_interface import BronkhorstFlowmeter, FlowmeterConfig

# Configuration du logging pour voir les messages
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def main():
    """Fonction principale."""
    # Configuration de la connexion
    # Adaptez le port série selon votre système:
    # - Linux: '/dev/ttyUSB0', '/dev/ttyACM0', etc.
    # - Windows: 'COM3', 'COM4', etc.
    # - macOS: '/dev/tty.usbserial-*'

    config = FlowmeterConfig(
        port='/dev/ttyUSB0',  # À adapter à votre configuration
        address=3,             # Adresse du débimètre sur le bus
        baudrate=38400,
        timeout=1.0
    )

    # Création de l'instance du débimètre
    flowmeter = BronkhorstFlowmeter(config)

    try:
        # Connexion au débimètre
        print("Connexion au débimètre...")
        flowmeter.connect()

        # Affichage des informations du débimètre
        if flowmeter.device_info:
            print("\n=== Informations du débimètre ===")
            print(f"Modèle: {flowmeter.device_info.model}")
            print(f"Numéro de série: {flowmeter.device_info.serial_number}")
            print(f"Fluide: {flowmeter.device_info.fluid_name}")
            print(f"Capacité: {flowmeter.device_info.capacity} {flowmeter.device_info.capacity_unit}")

        # Lecture du débit
        print("\n=== Lecture du débit ===")
        flow_data = flowmeter.read_flow()
        print(f"Débit mesuré: {flow_data.flow:.3f} {flow_data.unit}")
        print(f"Pourcentage: {flow_data.percentage:.2f}%")
        print(f"Horodatage: {flow_data.timestamp}")
        print(f"Statut: {flow_data.status.name}")

        # Si c'est un contrôleur avec setpoint
        if flow_data.setpoint is not None:
            print(f"Consigne: {flow_data.setpoint:.2f}%")

    except KeyboardInterrupt:
        print("\nInterruption utilisateur")
        sys.exit(0)

    except Exception as e:
        print(f"\nErreur: {e}", file=sys.stderr)
        sys.exit(1)

    finally:
        # Déconnexion propre
        if flowmeter.is_connected:
            print("\nDéconnexion...")
            flowmeter.disconnect()
            print("Terminé!")


if __name__ == "__main__":
    main()
