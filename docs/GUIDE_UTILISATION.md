# Guide d'utilisation - Interface Bronkhorst M15-AAD-HH-0-8

## Table des matières

1. [Installation et configuration](#installation-et-configuration)
2. [Premiers pas](#premiers-pas)
3. [Utilisation avancée](#utilisation-avancée)
4. [Acquisition de données](#acquisition-de-données)
5. [Dépannage](#dépannage)
6. [Référence API](#référence-api)

---

## Installation et configuration

### 1. Installation des dépendances

```bash
# Cloner le dépôt
git clone https://github.com/guillaumedivrechy/DEBIMETER.git
cd DEBIMETER

# Installer les dépendances
pip install -r requirements.txt
```

### 2. Configuration du port série

#### Linux

```bash
# Identifier le port série
ls /dev/tty* | grep -E '(USB|ACM)'

# Donner les permissions à l'utilisateur
sudo usermod -a -G dialout $USER

# Redémarrer la session ou :
newgrp dialout
```

#### Windows

1. Ouvrir le Gestionnaire de périphériques
2. Chercher dans "Ports (COM et LPT)"
3. Noter le numéro du port (ex: COM3)

#### macOS

```bash
# Identifier le port
ls /dev/tty.* | grep usb
```

### 3. Vérification de la connexion

```python
from bronkhorst_interface import BronkhorstFlowmeter, FlowmeterConfig

config = FlowmeterConfig(port='/dev/ttyUSB0', address=3)
flowmeter = BronkhorstFlowmeter(config)

try:
    flowmeter.connect()
    print(f"Connecté à: {flowmeter.device_info.model}")
    flowmeter.disconnect()
except Exception as e:
    print(f"Erreur: {e}")
```

---

## Premiers pas

### Lecture simple du débit

```python
from bronkhorst_interface import BronkhorstFlowmeter, FlowmeterConfig

# Configuration
config = FlowmeterConfig(
    port='/dev/ttyUSB0',
    address=3
)

# Connexion et lecture
with BronkhorstFlowmeter(config) as flowmeter:
    # Lecture d'une mesure
    flow_data = flowmeter.read_flow()

    # Affichage
    print(f"Débit: {flow_data.flow:.3f} {flow_data.unit}")
    print(f"Pourcentage: {flow_data.percentage:.2f}%")
```

### Informations du débimètre

```python
with BronkhorstFlowmeter(config) as flowmeter:
    info = flowmeter.device_info

    print(f"Modèle: {info.model}")
    print(f"S/N: {info.serial_number}")
    print(f"Fluide: {info.fluid_name}")
    print(f"Capacité: {info.capacity} {info.capacity_unit}")
```

---

## Utilisation avancée

### Lecture de toutes les mesures

```python
with BronkhorstFlowmeter(config) as flowmeter:
    # Lecture complète
    batch = flowmeter.read_all()

    # Débit
    print(f"Débit: {batch.flow_data.flow:.3f} {batch.flow_data.unit}")

    # Température (si disponible)
    if batch.temperature_data:
        print(f"Température: {batch.temperature_data.temperature:.1f}°C")

    # Pression (si disponible)
    if batch.pressure_data:
        print(f"Pression: {batch.pressure_data.pressure:.3f} bar")
```

### Configuration personnalisée

```python
from bronkhorst_interface import FlowmeterConfig

# Configuration avancée
config = FlowmeterConfig(
    port='/dev/ttyUSB0',
    address=3,
    baudrate=38400,      # Vitesse par défaut Bronkhorst
    timeout=2.0,         # Timeout augmenté
    write_timeout=2.0,
    max_retries=5        # Plus de tentatives
)
```

### Gestion des erreurs

```python
from bronkhorst_interface import (
    BronkhorstFlowmeter,
    ConnectionError,
    CommunicationError,
    DataAcquisitionError
)

try:
    with BronkhorstFlowmeter(config) as flowmeter:
        flow_data = flowmeter.read_flow()
        print(f"Débit: {flow_data.flow}")

except ConnectionError as e:
    print(f"Impossible de se connecter: {e}")
    print(f"Port: {e.port}, Adresse: {e.address}")

except CommunicationError as e:
    print(f"Erreur de communication: {e}")
    if e.command:
        print(f"Commande: {e.command}")

except DataAcquisitionError as e:
    print(f"Erreur d'acquisition: {e}")
    print(f"Type: {e.data_type}")
```

---

## Acquisition de données

### Acquisition continue

```python
import time
from bronkhorst_interface import BronkhorstFlowmeter, FlowmeterConfig

config = FlowmeterConfig(port='/dev/ttyUSB0', address=3)

with BronkhorstFlowmeter(config) as flowmeter:
    # Acquisition pendant 60 secondes à 1 Hz
    measurements = flowmeter.acquire_continuous(
        duration=60.0,
        sample_rate=1.0
    )

    # Traitement des données
    flows = [m.flow for m in measurements]
    print(f"Échantillons: {len(measurements)}")
    print(f"Moyenne: {sum(flows)/len(flows):.3f}")
    print(f"Min: {min(flows):.3f}")
    print(f"Max: {max(flows):.3f}")
```

### Acquisition manuelle en boucle

```python
import time

with BronkhorstFlowmeter(config) as flowmeter:
    measurements = []

    try:
        for i in range(100):
            # Lecture
            flow_data = flowmeter.read_flow()
            measurements.append(flow_data)

            # Affichage
            print(f"[{i+1}] Débit: {flow_data.flow:.3f}")

            # Attente
            time.sleep(1.0)

    except KeyboardInterrupt:
        print(f"\nInterruption - {len(measurements)} mesures collectées")
```

### Sauvegarde en CSV

```python
import csv
from datetime import datetime

# Acquisition
with BronkhorstFlowmeter(config) as flowmeter:
    measurements = flowmeter.acquire_continuous(
        duration=30.0,
        sample_rate=2.0
    )

    # Sauvegarde
    filename = f"flow_{datetime.now():%Y%m%d_%H%M%S}.csv"

    with open(filename, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)

        # En-tête
        writer.writerow(['timestamp', 'flow', 'unit', 'percentage', 'status'])

        # Données
        for m in measurements:
            writer.writerow([
                m.timestamp.isoformat(),
                f"{m.flow:.3f}",
                m.unit.value,
                f"{m.percentage:.2f}",
                m.status.name
            ])

    print(f"Données sauvegardées dans {filename}")
```

### Sauvegarde en JSON

```python
import json
from datetime import datetime

with BronkhorstFlowmeter(config) as flowmeter:
    measurements = flowmeter.acquire_continuous(
        duration=10.0,
        sample_rate=1.0
    )

    # Conversion en dictionnaires
    data = {
        'device': {
            'model': flowmeter.device_info.model,
            'serial_number': flowmeter.device_info.serial_number,
            'capacity': flowmeter.device_info.capacity,
            'unit': flowmeter.device_info.capacity_unit.value
        },
        'measurements': [m.to_dict() for m in measurements]
    }

    # Sauvegarde
    filename = f"flow_{datetime.now():%Y%m%d_%H%M%S}.json"
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

    print(f"Données sauvegardées dans {filename}")
```

---

## Dépannage

### Problème: Port série non trouvé

**Symptômes:**
```
ConnectionError: [Errno 2] No such file or directory: '/dev/ttyUSB0'
```

**Solutions:**

1. Vérifier que le débimètre est branché
2. Identifier le bon port:
   ```bash
   # Linux
   ls /dev/tty* | grep -E '(USB|ACM)'

   # Windows: Gestionnaire de périphériques
   ```

### Problème: Permission refusée

**Symptômes:**
```
PermissionError: [Errno 13] Permission denied: '/dev/ttyUSB0'
```

**Solutions:**

Linux:
```bash
# Ajouter l'utilisateur au groupe dialout
sudo usermod -a -G dialout $USER

# Se déconnecter et se reconnecter, ou:
newgrp dialout
```

### Problème: Pas de réponse du débimètre

**Symptômes:**
```
CommunicationError: Timeout
```

**Solutions:**

1. Vérifier l'adresse du débimètre (par défaut: 3)
2. Vérifier la vitesse de communication (par défaut: 38400)
3. Vérifier que le câble est bien connecté
4. Tester avec le logiciel FlowDDE de Bronkhorst

### Problème: Données incohérentes

**Solutions:**

1. Vérifier que le débit est dans la plage normale
2. Vérifier la calibration du débimètre
3. Vérifier le type de fluide configuré
4. Augmenter le délai entre les mesures

### Activer le mode debug

```python
import logging

# Activer le logging détaillé
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Utiliser l'interface normalement
flowmeter = BronkhorstFlowmeter(config)
# ...
```

---

## Référence API

### Classe BronkhorstFlowmeter

#### Méthodes de connexion

- `connect()` : Établit la connexion
- `disconnect()` : Ferme la connexion
- `is_connected` : Propriété indiquant l'état de connexion

#### Méthodes de lecture

- `read_flow()` : Lit le débit → `FlowData`
- `read_temperature()` : Lit la température → `TemperatureData`
- `read_pressure()` : Lit la pression → `PressureData`
- `read_all()` : Lit toutes les mesures → `MeasurementBatch`

#### Méthodes de contrôle

- `set_flow_setpoint(setpoint)` : Définit la consigne (contrôleurs uniquement)

#### Méthodes d'acquisition

- `acquire_continuous(duration, sample_rate)` : Acquisition continue → `List[FlowData]`

#### Propriétés

- `device_info` : Informations du débimètre → `DeviceInfo`
- `config` : Configuration actuelle → `FlowmeterConfig`

### Modèles de données

#### FlowData

```python
FlowData(
    flow: float,              # Débit mesuré
    unit: FlowUnit,          # Unité
    timestamp: datetime,     # Horodatage
    percentage: float,       # Pourcentage (0-100)
    setpoint: float,         # Consigne (optionnel)
    status: FlowmeterStatus  # Statut
)
```

#### FlowmeterConfig

```python
FlowmeterConfig(
    port: str,              # Port série (obligatoire)
    address: int = 3,       # Adresse bus
    baudrate: int = 38400,  # Vitesse
    timeout: float = 1.0,   # Timeout lecture
    write_timeout: float = 1.0,  # Timeout écriture
    max_retries: int = 3    # Nombre de tentatives
)
```

#### DeviceInfo

```python
DeviceInfo(
    serial_number: str,     # Numéro de série
    model: str,             # Modèle
    fluid_name: str,        # Fluide
    capacity: float,        # Capacité max
    capacity_unit: FlowUnit # Unité de capacité
)
```

---

## Bonnes pratiques

### 1. Toujours utiliser le context manager

```python
# ✅ Bon
with BronkhorstFlowmeter(config) as flowmeter:
    flow_data = flowmeter.read_flow()

# ❌ Moins bon
flowmeter = BronkhorstFlowmeter(config)
flowmeter.connect()
flow_data = flowmeter.read_flow()
flowmeter.disconnect()  # Peut être oublié en cas d'erreur
```

### 2. Gérer les exceptions

```python
# ✅ Bon
try:
    with BronkhorstFlowmeter(config) as flowmeter:
        flow_data = flowmeter.read_flow()
except ConnectionError as e:
    logger.error(f"Connexion impossible: {e}")
except CommunicationError as e:
    logger.error(f"Erreur de communication: {e}")
```

### 3. Configurer le logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='flowmeter.log'
)
```

### 4. Valider les données

```python
flow_data = flowmeter.read_flow()

# Vérifier la plage
if 0 <= flow_data.flow <= flowmeter.device_info.capacity:
    # Donnée valide
    process_data(flow_data)
else:
    logger.warning(f"Débit hors plage: {flow_data.flow}")
```

### 5. Gérer les interruptions

```python
try:
    measurements = flowmeter.acquire_continuous(
        duration=3600,  # 1 heure
        sample_rate=1.0
    )
except KeyboardInterrupt:
    logger.info("Acquisition interrompue par l'utilisateur")
    # Sauvegarder ce qui a été acquis
    save_measurements(measurements)
```

---

## Support

Pour toute question ou problème:

1. Consultez la documentation du débimètre Bronkhorst
2. Vérifiez les issues GitHub
3. Consultez la documentation de `bronkhorst-propar`
4. Contactez le support Bronkhorst pour les problèmes matériels
