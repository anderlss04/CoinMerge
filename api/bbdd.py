from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, UniqueConstraint, Boolean, Text
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.orm import declarative_base
from passlib.hash import bcrypt
from dotenv import load_dotenv
import os

# Cargar variables de entorno
load_dotenv()

# Obtener configuración de la base de datos desde variables de entorno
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

# Crear un engine para la conexión a la base de datos
engine = create_engine(db_url,
                       echo=True,
                       pool_size=10,
                       max_overflow=20)

# Crear una sesión
Session = sessionmaker(bind=engine)
session = Session()

# Crear la base declarativa
Base = declarative_base()

class User(Base):
    __tablename__ = 'user'

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    active = Column(Boolean, nullable=False, default=False) 
    api_credentials = relationship('ApiCredential', uselist=False, back_populates='user')
    login_credentials = relationship('LoginCredential', uselist=False, back_populates='user')
    cookies = relationship('Cookie', back_populates='user')

    def __init__(self, username, email, password):
        self.username = username
        self.email = email
        self.login_credentials = LoginCredential(password_hash=bcrypt.hash(str(password)), user=self)

    def __repr__(self):
        return f'User: {self.username}'
    
    @property  # Añade el decorador @property para que funcione correctamente con Flask-Login
    def is_active(self):
        return self.active  

class ApiCredential(Base):
    __tablename__  = 'api_credential'

    id = Column(Integer, primary_key=True, autoincrement=True)
    exchange = Column(String(100), nullable=False)
    # Campos encriptados (Text permite almacenar strings más largos)
    api_key_encrypted = Column(Text, nullable=False)
    api_secret_encrypted = Column(Text, nullable=False)
    api_password_encrypted = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey('user.id'))
    user = relationship('User', back_populates='api_credentials')

    def __repr__(self):
        return f'ApiCredential for user {self.user.username} - Exchange: {self.exchange}'

    def set_credentials(self, api_key: str, api_secret: str, api_password: str = None):
        """
        Encripta y almacena las credenciales de API.

        Args:
            api_key: API key en texto plano
            api_secret: API secret en texto plano
            api_password: API password en texto plano (opcional)
        """
        from crypto_utils import encrypt_api_credentials

        encrypted = encrypt_api_credentials(api_key, api_secret, api_password)
        self.api_key_encrypted = encrypted['api_key_encrypted']
        self.api_secret_encrypted = encrypted['api_secret_encrypted']
        self.api_password_encrypted = encrypted['api_password_encrypted']

    def get_credentials(self) -> dict:
        """
        Desencripta y retorna las credenciales de API.

        Returns:
            Diccionario con las credenciales desencriptadas
        """
        from crypto_utils import decrypt_api_credentials

        return decrypt_api_credentials(
            self.api_key_encrypted,
            self.api_secret_encrypted,
            self.api_password_encrypted
        )

# Resto del código de la clase ApiCredential

class LoginCredential(Base):
    __tablename__  = 'login_credential'

    id = Column(Integer, primary_key=True, autoincrement=True)
    password_hash = Column(String(100), nullable=False)
    user_id = Column(Integer, ForeignKey('user.id'))
    user = relationship('User', back_populates='login_credentials')

    def check_password(self, password):
        return bcrypt.verify(password, self.password_hash)

    def __repr__(self):
        return f'LoginCredential for user {self.user.username}'

    # Resto del código de la clase LoginCredential

class Cookie(Base):
    __tablename__  = 'cookie' 

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    value = Column(String(100), nullable=False)
    user_id = Column(Integer, ForeignKey('user.id'))
    user = relationship('User', back_populates='cookies')

    def __repr__(self):
        return f'Cookie for user {self.user.username}'

    # Resto del código de la clase Cookie

# Especificar el orden de las tablas en la creación de la base de datos
Base.metadata.create_all(bind=engine, tables=[User.__table__, ApiCredential.__table__, LoginCredential.__table__, Cookie.__table__])

# # Crear un usuario
# user = User(username='testuser', email='testuser@example.com', password='testpassword')

# # Añadir el usuario a la sesión
# session.add(user)

# # Guardar los cambios en la base de datos
# session.commit()
