#!/usr/bin/env python3
"""
Exemple d'acquisition continue de données.

Ce script démontre comment:
- Acquérir des données en continu
- Sauvegarder les données dans un fichier CSV
- Afficher des statistiques
"""

import csv
import logging
from datetime import datetime
from pathlib import Path
from bronkhorst_interface import BronkhorstFlowmeter, FlowmeterConfig

logging.basicConfig(level=logging.INFO)


def main():
    """Fonction principale."""
    config = FlowmeterConfig(
        port='/dev/ttyUSB0',  # À adapter
        address=3
    )

    # Paramètres d'acquisition
    duration = 30.0        # Durée d'acquisition en secondes
    sample_rate = 2.0      # Taux d'échantillonnage en Hz (2 mesures par seconde)

    print(f"Acquisition continue:")
    print(f"  Durée: {duration} secondes")
    print(f"  Taux: {sample_rate} Hz")
    print(f"  Échantillons attendus: ~{int(duration * sample_rate)}")

    try:
        with BronkhorstFlowmeter(config) as flowmeter:
            info = flowmeter.device_info
            print(f"\nDébimètre: {info.model}")
            print(f"Capacité: {info.capacity} {info.capacity_unit}")

            # Acquisition des données
            print("\nDébut de l'acquisition (Ctrl+C pour arrêter)...")
            measurements = flowmeter.acquire_continuous(
                duration=duration,
                sample_rate=sample_rate
            )

            # Affichage des statistiques
            print(f"\n=== Statistiques ===")
            print(f"Nombre d'échantillons: {len(measurements)}")

            if measurements:
                flows = [m.flow for m in measurements]
                print(f"Débit moyen: {sum(flows) / len(flows):.3f} {info.capacity_unit}")
                print(f"Débit min: {min(flows):.3f} {info.capacity_unit}")
                print(f"Débit max: {max(flows):.3f} {info.capacity_unit}")

                # Sauvegarde dans un fichier CSV
                timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"flow_data_{timestamp_str}.csv"

                print(f"\nSauvegarde dans '{filename}'...")
                save_to_csv(measurements, filename, info.capacity_unit.value)
                print("Sauvegarde terminée!")

    except KeyboardInterrupt:
        print("\nAcquisition interrompue par l'utilisateur")
    except Exception as e:
        print(f"Erreur: {e}")


def save_to_csv(measurements, filename, unit):
    """
    Sauvegarde les mesures dans un fichier CSV.

    Args:
        measurements: Liste des mesures FlowData
        filename: Nom du fichier CSV
        unit: Unité de mesure
    """
    with open(filename, 'w', newline='') as csvfile:
        fieldnames = [
            'timestamp',
            f'flow ({unit})',
            'percentage (%)',
            'status'
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for measurement in measurements:
            writer.writerow({
                'timestamp': measurement.timestamp.isoformat(),
                f'flow ({unit})': f"{measurement.flow:.3f}",
                'percentage (%)': f"{measurement.percentage:.2f}",
                'status': measurement.status.name
            })


if __name__ == "__main__":
    main()
