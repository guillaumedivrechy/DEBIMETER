"""
Exceptions personnalisées pour l'interface Bronkhorst.

Ce module définit une hiérarchie d'exceptions spécifiques pour gérer
les différents types d'erreurs pouvant survenir lors de l'utilisation
du débimètre Bronkhorst.
"""


class BronkhorstError(Exception):
    """
    Classe de base pour toutes les exceptions Bronkhorst.

    Cette exception sert de classe parent pour toutes les erreurs
    spécifiques au débimètre Bronkhorst, permettant une gestion
    d'erreurs hiérarchique.
    """
    pass


class ConnectionError(BronkhorstError):
    """
    Exception levée lors d'erreurs de connexion au débimètre.

    Cette exception est levée quand:
    - Le port série ne peut pas être ouvert
    - La connexion au débimètre échoue
    - Le débimètre ne répond pas
    - La connexion est perdue de manière inattendue

    Attributs:
        message: Description de l'erreur de connexion
        port: Port série utilisé (optionnel)
        address: Adresse du débimètre (optionnel)
    """

    def __init__(
        self,
        message: str,
        port: str | None = None,
        address: int | None = None
    ) -> None:
        """
        Initialise l'exception de connexion.

        Args:
            message: Description de l'erreur
            port: Port série concerné
            address: Adresse du débimètre concerné
        """
        self.port = port
        self.address = address

        full_message = message
        if port:
            full_message += f" (port: {port})"
        if address:
            full_message += f" (adresse: {address})"

        super().__init__(full_message)


class CommunicationError(BronkhorstError):
    """
    Exception levée lors d'erreurs de communication avec le débimètre.

    Cette exception est levée quand:
    - Une commande ne reçoit pas de réponse
    - La réponse est corrompue ou invalide
    - Un timeout se produit
    - Une erreur de checksum est détectée

    Attributs:
        message: Description de l'erreur de communication
        command: Commande qui a échoué (optionnel)
    """

    def __init__(self, message: str, command: str | None = None) -> None:
        """
        Initialise l'exception de communication.

        Args:
            message: Description de l'erreur
            command: Commande qui a causé l'erreur
        """
        self.command = command

        full_message = message
        if command:
            full_message += f" (commande: {command})"

        super().__init__(full_message)


class ConfigurationError(BronkhorstError):
    """
    Exception levée lors d'erreurs de configuration.

    Cette exception est levée quand:
    - Les paramètres de configuration sont invalides
    - Un paramètre est hors limites
    - Une configuration incompatible est détectée

    Attributs:
        message: Description de l'erreur de configuration
        parameter: Nom du paramètre problématique (optionnel)
        value: Valeur invalide (optionnel)
    """

    def __init__(
        self,
        message: str,
        parameter: str | None = None,
        value: object | None = None
    ) -> None:
        """
        Initialise l'exception de configuration.

        Args:
            message: Description de l'erreur
            parameter: Nom du paramètre problématique
            value: Valeur invalide fournie
        """
        self.parameter = parameter
        self.value = value

        full_message = message
        if parameter:
            full_message += f" (paramètre: {parameter})"
        if value is not None:
            full_message += f" (valeur: {value})"

        super().__init__(full_message)


class DataAcquisitionError(BronkhorstError):
    """
    Exception levée lors d'erreurs d'acquisition de données.

    Cette exception est levée quand:
    - Les données lues sont invalides
    - Une conversion de données échoue
    - Les données sont hors plage attendue

    Attributs:
        message: Description de l'erreur d'acquisition
        data_type: Type de donnée concernée (optionnel)
    """

    def __init__(self, message: str, data_type: str | None = None) -> None:
        """
        Initialise l'exception d'acquisition de données.

        Args:
            message: Description de l'erreur
            data_type: Type de donnée concernée (ex: 'flow', 'temperature', 'pressure')
        """
        self.data_type = data_type

        full_message = message
        if data_type:
            full_message += f" (type: {data_type})"

        super().__init__(full_message)
