#!/usr/bin/env python3
"""
Exemple de contrôle avec setpoint.

Ce script démontre comment définir une consigne de débit
(uniquement pour les contrôleurs de débit, pas les débimètres simples).

ATTENTION: Ce script ne fonctionne que sur les contrôleurs de débit,
pas sur les débimètres simples comme le M15-AAD-HH-0-8 qui ne peuvent
que mesurer.
"""

import time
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
            info = flowmeter.device_info
            print(f"Contrôleur: {info.model}")
            print(f"Capacité: {info.capacity} {info.capacity_unit}")

            # Définition de différentes consignes
            setpoints = [0.0, info.capacity * 0.25, info.capacity * 0.5, info.capacity * 0.75]

            for setpoint in setpoints:
                print(f"\n=== Consigne: {setpoint:.2f} {info.capacity_unit} ===")

                # Définition de la consigne
                flowmeter.set_flow_setpoint(setpoint)
                print("Consigne définie, attente de stabilisation...")

                # Attente de stabilisation
                time.sleep(2.0)

                # Lecture de la mesure
                flow_data = flowmeter.read_flow()
                print(f"Débit mesuré: {flow_data.flow:.3f} {flow_data.unit}")

                if flow_data.setpoint is not None:
                    setpoint_value = (flow_data.setpoint / 100.0) * info.capacity
                    print(f"Consigne lue: {setpoint_value:.3f} {info.capacity_unit}")

            # Retour à zéro
            print("\n=== Retour à zéro ===")
            flowmeter.set_flow_setpoint(0.0)
            print("Consigne remise à zéro")

    except Exception as e:
        print(f"Erreur: {e}")
        print("\nNote: Si vous avez un débimètre simple (pas un contrôleur),")
        print("cette fonctionnalité n'est pas disponible.")


if __name__ == "__main__":
    main()
