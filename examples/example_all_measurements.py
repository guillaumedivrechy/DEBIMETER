#!/usr/bin/env python3
"""
Exemple de lecture de toutes les mesures disponibles.

Ce script démontre comment lire simultanément:
- Le débit
- La température
- La pression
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

    try:
        with BronkhorstFlowmeter(config) as flowmeter:
            print(f"Débimètre: {flowmeter.device_info.model}\n")

            # Lecture de toutes les mesures
            batch = flowmeter.read_all()

            # Affichage du débit
            print("=== Débit ===")
            print(f"  Valeur: {batch.flow_data.flow:.3f} {batch.flow_data.unit}")
            print(f"  Pourcentage: {batch.flow_data.percentage:.2f}%")
            print(f"  Statut: {batch.flow_data.status.name}")

            # Affichage de la température (si disponible)
            if batch.temperature_data:
                print("\n=== Température ===")
                print(f"  Valeur: {batch.temperature_data.temperature:.1f} {batch.temperature_data.unit}")

            # Affichage de la pression (si disponible)
            if batch.pressure_data:
                print("\n=== Pression ===")
                print(f"  Valeur: {batch.pressure_data.pressure:.3f} {batch.pressure_data.unit}")

            # Horodatage
            print(f"\nHorodatage: {batch.timestamp}")

    except Exception as e:
        print(f"Erreur: {e}")


if __name__ == "__main__":
    main()
