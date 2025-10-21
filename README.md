# CoinMerge

## Descripción

**CoinMerge** es una plataforma web avanzada de gestión multi-exchange para criptomonedas. Permite a los usuarios conectar múltiples exchanges (Binance, Kucoin, Gate.io, Coinbase) desde una única interfaz unificada, proporcionando una visión completa de su portfolio, ejecutar operaciones y monitorear el mercado en tiempo real.

## Características Principales

### Portfolio Tracking Unificado
- **Vista consolidada** de todos tus activos a través de múltiples exchanges
- **Gráficos interactivos** (Pie charts, Bar charts) de distribución de activos
- **Métricas en tiempo real**: Valor total en USD, top assets, distribución por exchange
- **Actualización automática** cada 30 segundos
- **Tabla detallada** con todos los activos y sus valores

### Gestión Multi-Exchange
- **Conexión segura** a múltiples exchanges mediante API keys encriptadas
- **Operaciones unificadas**: Compra/venta desde una sola interfaz
- **Historial de órdenes** consolidado
- **Monitoreo de mercado** con datos de CoinGecko

### Seguridad Avanzada
- **Encriptación de credenciales**: API keys almacenadas con criptografía Fernet
- **Autenticación JWT** con tokens de acceso
- **Rate limiting** para prevenir abuso de API
- **Variables de entorno** para configuración sensible
- **Protección CORS** configurable

### Interfaz de Usuario
- **Tema oscuro/claro** completamente funcional
- **Diseño responsive** para móviles y desktop
- **Gráficos interactivos** con Recharts
- **Dashboard intuitivo** con Chakra UI
- **Experiencia optimizada** con componentes modernos

## Tecnologías Utilizadas

### Frontend
- **React 18.2** - Framework principal
- **Chakra UI 2.6** - Sistema de componentes con tema personalizado
- **Recharts 2.7** - Librería de gráficos para visualización de datos
- **React Router 6.10** - Navegación SPA
- **Tailwind CSS 3.3** - Utilidades CSS
- **Framer Motion** - Animaciones

### Backend
- **Flask 2.3** - Framework web Python
- **Flask-RESTful** - API REST
- **Flask-JWT-Extended** - Autenticación JWT
- **Flask-Limiter** - Rate limiting
- **SQLAlchemy 2.0** - ORM para base de datos
- **CCXT 4.0** - Librería unificada para exchanges
- **Cryptography 41.0** - Encriptación de datos sensibles
- **Python-dotenv** - Gestión de variables de entorno

### Base de Datos
- **MySQL/MariaDB** con PyMySQL connector

## Instalación y Configuración

### Requisitos Previos
- Node.js 14+
- Python 3.8+
- MySQL/MariaDB
- Git

### Backend (API)

1. **Instalar dependencias Python:**
```bash
cd api
pip install -r requirements.txt
```

2. **Configurar variables de entorno:**
```bash
cp .env.example .env
# Editar .env con tu configuración
```

3. **Generar clave de encriptación:**
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Copiar el resultado en .env como ENCRYPTION_KEY
```

4. **Crear base de datos:**
```sql
CREATE DATABASE coinmerge CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

5. **Ejecutar la aplicación:**
```bash
python api.py
```

### Frontend (React)

1. **Instalar dependencias:**
```bash
npm install
```

2. **Iniciar servidor de desarrollo:**
```bash
npm start
```

3. **Compilar para producción:**
```bash
npm run build
```

## Migración de Base de Datos

Si tienes una versión anterior de CoinMerge con credenciales sin encriptar:

```bash
cd api
python migrate_database.py
```

Este script:
- Crea columnas encriptadas en la tabla `api_credential`
- Encripta automáticamente las credenciales existentes
- Mantiene las columnas antiguas para seguridad (elimínalas manualmente después de verificar)

## Estructura del Proyecto

```
CoinMerge/
├── api/                          # Backend Python/Flask
│   ├── api.py                    # Aplicación principal Flask
│   ├── bbdd.py                   # Modelos de base de datos
│   ├── crypto_utils.py           # Utilidades de encriptación
│   ├── portfolio_service.py      # Servicio de portfolio tracking
│   ├── migrate_database.py       # Script de migración
│   ├── requirements.txt          # Dependencias Python
│   └── .env.example              # Ejemplo de configuración
│
├── src/                          # Frontend React
│   ├── components/               # Componentes React
│   │   ├── Dashboard.jsx         # Dashboard principal
│   │   ├── PortfolioOverview.jsx # Vista del portfolio
│   │   ├── MainConectar.jsx      # Conexión a exchanges
│   │   ├── ColorModeToggle.jsx   # Toggle tema oscuro/claro
│   │   └── ...
│   ├── theme.js                  # Tema personalizado Chakra UI
│   ├── App.js                    # Componente raíz
│   └── index.js                  # Punto de entrada
│
├── package.json                  # Dependencias Node.js
└── README.md                     # Este archivo
```

## Endpoints de la API

### Autenticación
- `POST /registro` - Registrar nuevo usuario
- `POST /login` - Iniciar sesión (devuelve JWT)
- `POST /logout` - Cerrar sesión
- `GET /usuario` - Información del usuario actual
- `GET /sesion_iniciada` - Verificar sesión activa

### Exchanges
- `GET /exchanges` - Listar exchanges disponibles
- `POST /exchanges/<exchange>` - Conectar exchange (guarda API keys encriptadas)
- `GET /exchanges/<exchange>/saldo` - Obtener balance del exchange
- `GET /exchanges/<exchange>/ordenes` - Obtener órdenes activas
- `DELETE /exchanges/<exchange>/ordenes/<id>` - Cancelar orden
- `GET /exchanges/<exchange>/historial` - Historial de transacciones

### Portfolio
- `GET /portfolio` - Resumen completo del portfolio
- `GET /portfolio/balance` - Balance consolidado de todos los exchanges
- `GET /portfolio/value` - Valor del portfolio en USD

### Mercado
- `GET /listado100` - Top 150 criptomonedas por market cap

## Seguridad

### Mejores Prácticas Implementadas

1. **Encriptación de Credenciales**
   - Las API keys se almacenan encriptadas en la base de datos
   - Utiliza Fernet (symmetric encryption) de la librería `cryptography`
   - Nunca se exponen en texto plano

2. **Autenticación JWT**
   - Tokens de acceso con expiración de 20 minutos
   - Verificación de tokens revocados
   - Actualización automática de última actividad

3. **Rate Limiting**
   - 100 peticiones por hora por defecto
   - Configurable por endpoint
   - Previene ataques DDoS

4. **Variables de Entorno**
   - Todas las configuraciones sensibles en `.env`
   - No se incluyen en el repositorio (.gitignore)
   - Archivo de ejemplo `.env.example` incluido

5. **CORS**
   - Configuración restrictiva de orígenes permitidos
   - Headers personalizables

## Uso

### 1. Registro e Inicio de Sesión
1. Accede a `/login`
2. Crea una cuenta o inicia sesión
3. Serás redirigido al Dashboard

### 2. Conectar Exchanges
1. Ve a "Conectar Exchange" en el sidebar
2. Selecciona tu exchange (Binance, Kucoin, Gate.io, Coinbase)
3. Ingresa tus credenciales de API:
   - API Key
   - API Secret
   - API Passphrase (si aplica)
4. Las credenciales se guardarán de forma segura y encriptada

### 3. Ver Portfolio
1. Haz clic en "Portfolio" en el sidebar
2. Visualiza:
   - Valor total de tu portfolio en USD
   - Distribución de activos (gráfico circular)
   - Distribución por exchange (gráfico de barras)
   - Top 5 activos por valor
   - Tabla completa de todos los activos

### 4. Operar
1. Ve a "Operaciones"
2. Selecciona el par de trading
3. Elige el tipo de orden (market, limit, stop-loss, stop-limit)
4. Ejecuta la operación

### 5. Tema Oscuro/Claro
- Haz clic en el ícono de luna/sol en el header
- El tema se guardará automáticamente

## Roadmap Futuro

- [ ] Historial de valor del portfolio (gráfico temporal)
- [ ] Alertas de precio personalizadas
- [ ] Bots de trading automatizados
- [ ] Soporte para más exchanges (Kraken, Bybit, OKX)
- [ ] Portfolio compartido (modo lectura)
- [ ] Análisis técnico avanzado
- [ ] Aplicación móvil nativa
- [ ] Autenticación de dos factores (2FA)
- [ ] Exportación de reportes (PDF, Excel)

## Contribución

Las contribuciones son bienvenidas. Por favor:

1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## Licencia

Este proyecto está bajo la licencia MIT. Ver el archivo `LICENSE` para más detalles.

## Estado del Proyecto

**Estado actual:** En desarrollo activo

**Versión:** 1.0.0-beta

**Última actualización:** Octubre 2025
