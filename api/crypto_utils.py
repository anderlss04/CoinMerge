"""
Módulo de utilidades de criptografía para encriptar/desencriptar datos sensibles
como API keys y secretos de exchanges.
"""

from cryptography.fernet import Fernet
import os
from dotenv import load_dotenv
import base64

# Cargar variables de entorno
load_dotenv()


class CryptoManager:
    """
    Gestor de encriptación/desencriptación de datos sensibles.
    Utiliza Fernet (symmetric encryption) de la librería cryptography.
    """

    def __init__(self):
        """
        Inicializa el gestor de encriptación.
        La clave de encriptación debe estar en las variables de entorno.
        """
        encryption_key = os.getenv('ENCRYPTION_KEY')

        if not encryption_key:
            # Si no existe la clave, generar una nueva (solo para desarrollo)
            print("WARNING: No se encontró ENCRYPTION_KEY en .env. Generando una nueva...")
            print("IMPORTANTE: Guarda esta clave en tu archivo .env:")
            new_key = Fernet.generate_key()
            print(f"ENCRYPTION_KEY={new_key.decode()}")
            encryption_key = new_key.decode()

        # Asegurar que la clave está en bytes
        if isinstance(encryption_key, str):
            encryption_key = encryption_key.encode()

        self.cipher_suite = Fernet(encryption_key)

    def encrypt(self, data: str) -> str:
        """
        Encripta un string.

        Args:
            data: String a encriptar

        Returns:
            String encriptado en base64
        """
        if not data:
            return None

        # Convertir a bytes si es string
        if isinstance(data, str):
            data = data.encode()

        # Encriptar
        encrypted_data = self.cipher_suite.encrypt(data)

        # Retornar como string en base64
        return encrypted_data.decode()

    def decrypt(self, encrypted_data: str) -> str:
        """
        Desencripta un string encriptado.

        Args:
            encrypted_data: String encriptado en base64

        Returns:
            String desencriptado original
        """
        if not encrypted_data:
            return None

        # Convertir a bytes si es string
        if isinstance(encrypted_data, str):
            encrypted_data = encrypted_data.encode()

        # Desencriptar
        decrypted_data = self.cipher_suite.decrypt(encrypted_data)

        # Retornar como string
        return decrypted_data.decode()


# Instancia global del gestor de encriptación
crypto_manager = CryptoManager()


def encrypt_api_credentials(api_key: str, api_secret: str, api_password: str = None) -> dict:
    """
    Encripta las credenciales de API de un exchange.

    Args:
        api_key: API key del exchange
        api_secret: API secret del exchange
        api_password: API password del exchange (opcional, algunos exchanges lo requieren)

    Returns:
        Diccionario con las credenciales encriptadas
    """
    return {
        'api_key_encrypted': crypto_manager.encrypt(api_key),
        'api_secret_encrypted': crypto_manager.encrypt(api_secret),
        'api_password_encrypted': crypto_manager.encrypt(api_password) if api_password else None
    }


def decrypt_api_credentials(api_key_encrypted: str, api_secret_encrypted: str,
                           api_password_encrypted: str = None) -> dict:
    """
    Desencripta las credenciales de API de un exchange.

    Args:
        api_key_encrypted: API key encriptada
        api_secret_encrypted: API secret encriptado
        api_password_encrypted: API password encriptado (opcional)

    Returns:
        Diccionario con las credenciales desencriptadas
    """
    return {
        'api_key': crypto_manager.decrypt(api_key_encrypted),
        'api_secret': crypto_manager.decrypt(api_secret_encrypted),
        'api_password': crypto_manager.decrypt(api_password_encrypted) if api_password_encrypted else None
    }


if __name__ == '__main__':
    # Test del módulo
    print("Testing CryptoManager...")

    # Datos de prueba
    test_key = "test_api_key_12345"
    test_secret = "test_secret_67890"
    test_password = "test_password_abcde"

    # Encriptar
    encrypted = encrypt_api_credentials(test_key, test_secret, test_password)
    print(f"\nEncriptado:")
    print(f"API Key: {encrypted['api_key_encrypted']}")
    print(f"API Secret: {encrypted['api_secret_encrypted']}")
    print(f"API Password: {encrypted['api_password_encrypted']}")

    # Desencriptar
    decrypted = decrypt_api_credentials(
        encrypted['api_key_encrypted'],
        encrypted['api_secret_encrypted'],
        encrypted['api_password_encrypted']
    )
    print(f"\nDesencriptado:")
    print(f"API Key: {decrypted['api_key']}")
    print(f"API Secret: {decrypted['api_secret']}")
    print(f"API Password: {decrypted['api_password']}")

    # Verificar que coinciden
    assert test_key == decrypted['api_key']
    assert test_secret == decrypted['api_secret']
    assert test_password == decrypted['api_password']

    print("\n✓ Todas las pruebas pasaron correctamente!")
