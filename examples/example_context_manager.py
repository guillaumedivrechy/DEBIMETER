#!/usr/bin/env python3
"""
Exemple d'utilisation avec context manager.

Ce script démontre l'utilisation du context manager (with statement)
pour gérer automatiquement la connexion/déconnexion.
"""

import logging
from bronkhorst_interface import BronkhorstFlowmeter, FlowmeterConfig

logging.basicConfig(level=logging.INFO)


def main():
    """Fonction principale."""
    config = FlowmeterConfig(
        port='/dev/ttyUSB0',  # À adapter
        address=3
    )

    # Utilisation du context manager
    # La connexion est automatique à l'entrée du bloc
    # La déconnexion est automatique à la sortie du bloc
    print("Utilisation avec context manager (with):")

    try:
        with BronkhorstFlowmeter(config) as flowmeter:
            # Le débimètre est automatiquement connecté ici

            # Lecture des informations
            info = flowmeter.device_info
            print(f"\nDébimètre: {info.model} (S/N: {info.serial_number})")

            # Lecture d'une mesure
            flow_data = flowmeter.read_flow()
            print(f"Débit: {flow_data.flow:.3f} {flow_data.unit}")

        # Le débimètre est automatiquement déconnecté ici
        print("\nLe débimètre a été automatiquement déconnecté")

    except Exception as e:
        print(f"Erreur: {e}")


if __name__ == "__main__":
    main()
