# Interface Bronkhorst M15-AAD-HH-0-8

Interface Python professionnelle pour le pilotage et l'acquisition de données du débimètre Bronkhorst M15-AAD-HH-0-8.

## 📋 Description

Ce package fournit une interface complète et facile à utiliser pour contrôler les débimètres Bronkhorst utilisant le protocole ProPar via RS232/RS485. Il permet de :

- ✅ Se connecter au débimètre via port série
- ✅ Lire les mesures de débit, température et pression
- ✅ Contrôler le setpoint (pour les contrôleurs)
- ✅ Acquérir des données en continu
- ✅ Sauvegarder les données
- ✅ Gérer les erreurs de manière robuste

## 🔧 Installation

### Prérequis

- Python >= 3.8
- Port série disponible (USB-Serial, RS232, RS485)
- Débimètre Bronkhorst compatible ProPar

### Installation des dépendances

```bash
# Cloner le dépôt
git clone https://github.com/guillaumedivrechy/DEBIMETER.git
cd DEBIMETER

# Installer les dépendances
pip install -r requirements.txt

# Ou installer en mode développement
pip install -e .
```

### Dépendances principales

- `pyserial` : Communication série
- `bronkhorst-propar` : Protocole ProPar officiel Bronkhorst
- `pydantic` : Validation des données
- `python-dateutil` : Gestion des dates

## 🚀 Utilisation rapide

### Exemple basique

```python
from bronkhorst_interface import BronkhorstFlowmeter, FlowmeterConfig

# Configuration
config = FlowmeterConfig(
    port='/dev/ttyUSB0',  # Adapter selon votre système
    address=3              # Adresse du débimètre
)

# Connexion et lecture
flowmeter = BronkhorstFlowmeter(config)
flowmeter.connect()

# Lecture d'une mesure
flow_data = flowmeter.read_flow()
print(f"Débit: {flow_data.flow:.3f} {flow_data.unit}")

flowmeter.disconnect()
```

### Avec context manager (recommandé)

```python
from bronkhorst_interface import BronkhorstFlowmeter, FlowmeterConfig

config = FlowmeterConfig(port='/dev/ttyUSB0', address=3)

# Connexion/déconnexion automatique
with BronkhorstFlowmeter(config) as flowmeter:
    flow_data = flowmeter.read_flow()
    print(f"Débit: {flow_data.flow:.3f} {flow_data.unit}")
```

### Acquisition continue

```python
# Acquisition pendant 30 secondes à 2 Hz
measurements = flowmeter.acquire_continuous(
    duration=30.0,
    sample_rate=2.0
)

# Traitement des données
for measurement in measurements:
    print(f"{measurement.timestamp}: {measurement.flow:.3f}")
```

## 📚 Exemples

Le répertoire `examples/` contient des scripts d'exemple détaillés :

- `example_basic_usage.py` : Utilisation basique
- `example_context_manager.py` : Utilisation avec context manager
- `example_continuous_acquisition.py` : Acquisition continue et sauvegarde CSV
- `example_all_measurements.py` : Lecture de toutes les mesures
- `example_setpoint_control.py` : Contrôle avec setpoint (contrôleurs uniquement)

Pour exécuter un exemple :

```bash
python examples/example_basic_usage.py
```

## 🏗️ Architecture

### Structure du projet

```
DEBIMETER/
├── bronkhorst_interface/      # Package principal
│   ├── __init__.py            # Exports publics
│   ├── flowmeter.py           # Classe principale BronkhorstFlowmeter
│   ├── models.py              # Modèles de données (Pydantic)
│   ├── constants.py           # Constantes et énumérations
│   └── exceptions.py          # Exceptions personnalisées
├── examples/                  # Scripts d'exemple
├── tests/                     # Tests unitaires
├── docs/                      # Documentation
├── requirements.txt           # Dépendances
├── pyproject.toml            # Configuration du projet
└── README.md                 # Ce fichier
```

### Composants principaux

#### BronkhorstFlowmeter

Classe principale pour interagir avec le débimètre.

**Méthodes principales:**
- `connect()` : Établit la connexion
- `disconnect()` : Ferme la connexion
- `read_flow()` : Lit le débit
- `read_temperature()` : Lit la température
- `read_pressure()` : Lit la pression
- `read_all()` : Lit toutes les mesures
- `set_flow_setpoint()` : Définit la consigne (contrôleurs)
- `acquire_continuous()` : Acquisition continue

#### Modèles de données

- `FlowmeterConfig` : Configuration de connexion
- `DeviceInfo` : Informations du débimètre
- `FlowData` : Données de débit
- `TemperatureData` : Données de température
- `PressureData` : Données de pression
- `MeasurementBatch` : Lot de mesures combinées

#### Exceptions

- `BronkhorstError` : Exception de base
- `ConnectionError` : Erreurs de connexion
- `CommunicationError` : Erreurs de communication
- `ConfigurationError` : Erreurs de configuration
- `DataAcquisitionError` : Erreurs d'acquisition

## ⚙️ Configuration

### Paramètres de connexion

```python
config = FlowmeterConfig(
    port='/dev/ttyUSB0',    # Port série
    address=3,               # Adresse bus (1-120)
    baudrate=38400,         # Vitesse (défaut Bronkhorst)
    timeout=1.0,            # Timeout lecture (secondes)
    write_timeout=1.0,      # Timeout écriture (secondes)
    max_retries=3           # Nombre de tentatives
)
```

### Identification du port série

**Linux:**
```bash
# Liste les ports série disponibles
ls /dev/tty* | grep -E '(USB|ACM)'
# Exemple: /dev/ttyUSB0, /dev/ttyACM0
```

**Windows:**
```
Gestionnaire de périphériques → Ports (COM et LPT)
# Exemple: COM3, COM4
```

**macOS:**
```bash
ls /dev/tty.* | grep usb
# Exemple: /dev/tty.usbserial-XXXXX
```

### Vérification de l'adresse du débimètre

L'adresse bus par défaut est généralement **3**, mais elle peut être différente selon la configuration. Consultez la documentation du débimètre ou utilisez le logiciel FlowDDE de Bronkhorst pour vérifier.

## 🧪 Tests

```bash
# Installer les dépendances de développement
pip install -r requirements.txt

# Exécuter les tests
pytest

# Avec couverture
pytest --cov=bronkhorst_interface --cov-report=html
```

## 📖 Documentation détaillée

### Lecture des mesures

```python
# Débit
flow_data = flowmeter.read_flow()
print(f"Débit: {flow_data.flow} {flow_data.unit}")
print(f"Pourcentage: {flow_data.percentage}%")
print(f"Statut: {flow_data.status}")

# Température
temp_data = flowmeter.read_temperature()
print(f"Température: {temp_data.temperature} {temp_data.unit}")

# Pression
pressure_data = flowmeter.read_pressure()
print(f"Pression: {pressure_data.pressure} {pressure_data.unit}")

# Toutes les mesures
batch = flowmeter.read_all()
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

except ConnectionError as e:
    print(f"Erreur de connexion: {e}")
    print(f"Port: {e.port}, Adresse: {e.address}")

except CommunicationError as e:
    print(f"Erreur de communication: {e}")

except DataAcquisitionError as e:
    print(f"Erreur d'acquisition: {e}")
    print(f"Type de donnée: {e.data_type}")
```

### Logging

```python
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Le module utilisera automatiquement ce logger
flowmeter = BronkhorstFlowmeter(config)
```

## 🔬 Protocole ProPar

L'interface utilise le protocole ProPar de Bronkhorst, qui est un protocole propriétaire pour la communication avec les instruments Bronkhorst via RS232/RS485.

**Références:**
- Document Bronkhorst 9.17.027 - RS232 interface with ProPar protocol
- [Documentation officielle bronkhorst-propar](https://bronkhorst-propar.readthedocs.io/)

## 🛠️ Développement

### Qualité du code

Le code suit les meilleures pratiques Python :

- ✅ **PEP 8** : Style de code Python
- ✅ **PEP 257** : Docstrings
- ✅ **Type hints** : Annotations de types
- ✅ **Pydantic** : Validation des données
- ✅ **Logging** : Traçabilité
- ✅ **Exception handling** : Gestion robuste des erreurs
- ✅ **Context managers** : Gestion des ressources
- ✅ **Documentation** : Docstrings détaillées

### Formatage du code

```bash
# Black pour le formatage
black bronkhorst_interface/

# isort pour l'organisation des imports
isort bronkhorst_interface/

# MyPy pour la vérification des types
mypy bronkhorst_interface/

# Pylint pour l'analyse statique
pylint bronkhorst_interface/
```

## 🤝 Contribution

Les contributions sont les bienvenues ! Pour contribuer :

1. Fork le projet
2. Créez une branche pour votre fonctionnalité
3. Committez vos changements
4. Poussez vers la branche
5. Ouvrez une Pull Request

## 📝 Licence

MIT License

## 👥 Auteurs

DEBIMETER Project

## 🐛 Support

Pour signaler un bug ou demander une fonctionnalité, ouvrez une issue sur GitHub.

## 🔗 Liens utiles

- [Documentation Bronkhorst](https://www.bronkhorst.com/)
- [bronkhorst-propar sur PyPI](https://pypi.org/project/bronkhorst-propar/)
- [PySerial documentation](https://pyserial.readthedocs.io/)

## ⚠️ Notes importantes

- **M15-AAD-HH-0-8** est un débimètre (mesure uniquement), pas un contrôleur. La fonction `set_flow_setpoint()` ne fonctionne que sur les contrôleurs de débit.
- Vérifiez que votre utilisateur a les permissions d'accès au port série (groupe `dialout` sous Linux).
- Les valeurs de débit sont retournées dans l'unité de capacité configurée sur le débimètre.
- La précision des mesures dépend de la calibration et de la configuration du débimètre.

## 🔐 Permissions port série (Linux)

```bash
# Ajouter l'utilisateur au groupe dialout
sudo usermod -a -G dialout $USER

# Se déconnecter et se reconnecter pour appliquer les changements
# Ou recharger les groupes :
newgrp dialout
```
