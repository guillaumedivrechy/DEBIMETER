# Fichiers de référence du fournisseur Bronkhorst

Ce répertoire contient les fichiers source du fournisseur Bronkhorst pour référence.

## Fichiers

- `__init__.py` : Code source de la bibliothèque bronkhorst-propar (v1.2.0)
- `parameters.py` : Base de données des paramètres DDE ProPar
- `setup.py` : Configuration du package bronkhorst-propar

## Usage

Ces fichiers servent de **référence** pour l'implémentation de notre interface.
Ils ne sont pas exécutés directement mais utilisés pour comprendre:

- Les paramètres DDE corrects (MEASURE=8, SETPOINT=9, etc.)
- L'échelle Bronkhorst (0-32000 = 0-100%)
- Les méthodes de l'API (readParameter, writeParameter)
- Le protocole ProPar

## Source

Bibliothèque officielle : https://github.com/bronkhorst-developer/bronkhorst-propar

## Licence

MIT License - Copyright Bronkhorst
