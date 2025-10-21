"""
Script de migración de base de datos para actualizar la estructura de api_credential
y encriptar las credenciales existentes.

IMPORTANTE: Hacer backup de la base de datos antes de ejecutar este script.
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os
from crypto_utils import encrypt_api_credentials
from bbdd import session, ApiCredential, User

# Cargar variables de entorno
load_dotenv()

def migrate_database():
    """
    Ejecuta la migración de la base de datos.
    """
    print("=" * 60)
    print("MIGRACIÓN DE BASE DE DATOS - CoinMerge")
    print("=" * 60)
    print()
    print("Esta migración realizará los siguientes cambios:")
    print("1. Renombrar columnas en la tabla api_credential")
    print("2. Cambiar tipo de datos de VARCHAR a TEXT")
    print("3. Encriptar credenciales existentes")
    print()
    print("⚠️  ADVERTENCIA: Asegúrate de tener un backup de la base de datos")
    print()

    confirmacion = input("¿Deseas continuar? (si/no): ").lower()
    if confirmacion not in ['si', 's', 'yes', 'y']:
        print("Migración cancelada.")
        return

    try:
        # Obtener configuración de la base de datos
        DB_HOST = os.getenv('DB_HOST', 'localhost')
        DB_PORT = os.getenv('DB_PORT', '3306')
        DB_USER = os.getenv('DB_USER', 'root')
        DB_PASSWORD = os.getenv('DB_PASSWORD', '')
        DB_NAME = os.getenv('DB_NAME', 'coinmerge')

        # Construir URL de conexión
        db_url = f'mysql+pymysql://{DB_USER}'
        if DB_PASSWORD:
            db_url += f':{DB_PASSWORD}'
        db_url += f'@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4'

        engine = create_engine(db_url, echo=True)

        print("\n[1/4] Conectando a la base de datos...")
        with engine.connect() as connection:

            # Paso 1: Verificar si las columnas antiguas existen
            print("\n[2/4] Verificando estructura actual...")
            result = connection.execute(text("""
                SELECT COLUMN_NAME
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = :db_name
                AND TABLE_NAME = 'api_credential'
                AND COLUMN_NAME IN ('api_key', 'api_secret', 'api_password')
            """), {"db_name": DB_NAME})

            old_columns_exist = len(result.fetchall()) > 0

            if old_columns_exist:
                print("✓ Columnas antiguas detectadas. Procediendo con la migración...")

                # Paso 2: Obtener credenciales existentes ANTES de modificar la tabla
                print("\n[3/4] Obteniendo credenciales existentes...")
                credentials_data = []

                result = connection.execute(text("""
                    SELECT id, api_key, api_secret, api_password
                    FROM api_credential
                """))

                for row in result:
                    if row[1]:  # Si existe api_key
                        credentials_data.append({
                            'id': row[0],
                            'api_key': row[1],
                            'api_secret': row[2],
                            'api_password': row[3]
                        })

                print(f"✓ Se encontraron {len(credentials_data)} credenciales para migrar")

                # Paso 3: Modificar la estructura de la tabla
                print("\n[4/4] Modificando estructura de la tabla...")

                # Agregar nuevas columnas
                try:
                    connection.execute(text("""
                        ALTER TABLE api_credential
                        ADD COLUMN api_key_encrypted TEXT NULL,
                        ADD COLUMN api_secret_encrypted TEXT NULL,
                        ADD COLUMN api_password_encrypted TEXT NULL
                    """))
                    connection.commit()
                    print("✓ Nuevas columnas creadas")
                except Exception as e:
                    if "Duplicate column name" in str(e):
                        print("⚠️  Las nuevas columnas ya existen")
                    else:
                        raise

                # Paso 4: Encriptar y migrar datos
                print("\nEncriptando credenciales...")
                for cred in credentials_data:
                    encrypted = encrypt_api_credentials(
                        cred['api_key'],
                        cred['api_secret'],
                        cred['api_password']
                    )

                    connection.execute(text("""
                        UPDATE api_credential
                        SET api_key_encrypted = :api_key_enc,
                            api_secret_encrypted = :api_secret_enc,
                            api_password_encrypted = :api_password_enc
                        WHERE id = :id
                    """), {
                        'api_key_enc': encrypted['api_key_encrypted'],
                        'api_secret_enc': encrypted['api_secret_encrypted'],
                        'api_password_enc': encrypted['api_password_encrypted'],
                        'id': cred['id']
                    })
                    print(f"  ✓ Credencial ID {cred['id']} encriptada")

                connection.commit()

                # Paso 5: Eliminar columnas antiguas (OPCIONAL - comentado por seguridad)
                print("\n⚠️  Para eliminar las columnas antiguas, ejecuta manualmente:")
                print("""
                    ALTER TABLE api_credential
                    DROP COLUMN api_key,
                    DROP COLUMN api_secret,
                    DROP COLUMN api_password;
                """)
                print("\n⚠️  NO ejecutes esto hasta verificar que todo funciona correctamente")

            else:
                print("✓ La tabla ya está migrada o tiene la estructura correcta")

        print("\n" + "=" * 60)
        print("MIGRACIÓN COMPLETADA EXITOSAMENTE")
        print("=" * 60)
        print()
        print("Próximos pasos:")
        print("1. Verifica que la aplicación funciona correctamente")
        print("2. Prueba conectar un exchange")
        print("3. Una vez verificado, elimina las columnas antiguas manualmente")
        print()

    except Exception as e:
        print(f"\n❌ ERROR durante la migración: {str(e)}")
        print("\nLa migración ha fallado. Verifica tu base de datos.")
        raise


if __name__ == '__main__':
    migrate_database()
