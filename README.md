# Yape Receipt Validator API

API REST desarrollada en Python con FastAPI y Google Gemini 2.5 para validar y registrar operaciones de billeteras digitales de Perú (Yape).

## Características

- Análisis automático de imágenes de constancias de Yape usando Gemini 2.5
- Extracción de datos: remitente, destinatario, monto, fecha, hora, códigos de seguridad
- Almacenamiento en base de datos SQLite
- API REST con documentación automática (Swagger/OpenAPI)
- Validación automática con score de confianza
- Estadísticas de transacciones

## Tecnologías

- **Python 3.8+**
- **FastAPI**: Framework web moderno y rápido
- **Google Gemini 2.5**: Modelo de IA multimodal para análisis de imágenes
- **SQLAlchemy**: ORM para base de datos
- **SQLite**: Base de datos (puede cambiarse a PostgreSQL)
- **Pydantic**: Validación de datos

## Requisitos Previos

1. **Python 3.8 o superior**
2. **API Key de Google Gemini**
   - Obtén tu API key en: https://makersuite.google.com/app/apikey
   - O en: https://aistudio.google.com/app/apikey

## Instalación

### 1. Clonar el repositorio

```bash
git clone <url-del-repositorio>
cd Notificaciones
```

### 2. Crear entorno virtual

```bash
python -m venv venv

# En Linux/Mac
source venv/bin/activate

# En Windows
venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
# Copiar el archivo de ejemplo
cp .env.example .env

# Editar .env y agregar tu API key de Gemini
nano .env  # o usa tu editor preferido
```

Configurar en `.env`:
```
GEMINI_API_KEY=tu_api_key_aqui
DATABASE_URL=sqlite:///./yape_transactions.db
API_HOST=0.0.0.0
API_PORT=8000
```

## Uso

### Iniciar el servidor

```bash
python run.py
```

O directamente con uvicorn:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

El servidor estará disponible en:
- API: http://localhost:8000
- Documentación interactiva: http://localhost:8000/docs
- Documentación alternativa: http://localhost:8000/redoc

## Endpoints de la API

### 1. Subir y analizar constancia de Yape

```bash
POST /api/v1/upload
```

**Ejemplo con curl:**
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@ruta/a/imagen_yape.jpg"
```

**Ejemplo con Python:**
```python
import requests

url = "http://localhost:8000/api/v1/upload"
files = {"file": open("constancia_yape.jpg", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

**Respuesta:**
```json
{
  "success": true,
  "message": "Imagen procesada correctamente",
  "transaction_id": 1,
  "analysis": {
    "sender_name": "Juan Pérez",
    "sender_phone": "987654321",
    "receiver_name": "María García",
    "receiver_phone": "912345678",
    "amount": 150.50,
    "transaction_date": "15/01/2024",
    "transaction_time": "14:30",
    "security_code": "ABC123",
    "operation_number": "OP-123456789",
    "confidence_score": 0.95
  },
  "transaction": {
    "id": 1,
    "sender_name": "Juan Pérez",
    "amount": 150.50,
    "validation_status": "validated",
    "created_at": "2024-01-15T14:35:00"
  }
}
```

### 2. Obtener todas las transacciones

```bash
GET /api/v1/transactions?skip=0&limit=100
```

**Ejemplo:**
```bash
curl -X GET "http://localhost:8000/api/v1/transactions"
```

### 3. Obtener una transacción específica

```bash
GET /api/v1/transactions/{transaction_id}
```

**Ejemplo:**
```bash
curl -X GET "http://localhost:8000/api/v1/transactions/1"
```

### 4. Eliminar una transacción

```bash
DELETE /api/v1/transactions/{transaction_id}
```

**Ejemplo:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/transactions/1"
```

### 5. Obtener estadísticas

```bash
GET /api/v1/stats
```

**Ejemplo:**
```bash
curl -X GET "http://localhost:8000/api/v1/stats"
```

**Respuesta:**
```json
{
  "total_transactions": 25,
  "validated_transactions": 20,
  "pending_transactions": 5,
  "total_amount": 5750.50,
  "average_amount": 230.02
}
```

### 6. Health Check

```bash
GET /health
```

## Estructura del Proyecto

```
Notificaciones/
├── app/
│   ├── __init__.py
│   ├── main.py              # Aplicación FastAPI principal
│   ├── models.py            # Modelos de base de datos
│   ├── schemas.py           # Schemas de Pydantic
│   ├── database.py          # Configuración de base de datos
│   └── services/
│       ├── __init__.py
│       └── gemini_service.py # Servicio de Gemini
├── uploads/                 # Directorio para imágenes subidas
├── .env                     # Variables de entorno (no incluido en git)
├── .env.example             # Ejemplo de variables de entorno
├── .gitignore
├── requirements.txt         # Dependencias de Python
├── run.py                   # Script para ejecutar la aplicación
└── README.md
```

## Base de Datos

La aplicación usa SQLite por defecto. El esquema de la tabla `yape_transactions`:

| Campo              | Tipo      | Descripción                           |
|--------------------|-----------|---------------------------------------|
| id                 | Integer   | ID único (Primary Key)                |
| sender_name        | String    | Nombre del remitente                  |
| sender_phone       | String    | Teléfono del remitente                |
| receiver_name      | String    | Nombre del destinatario               |
| receiver_phone     | String    | Teléfono del destinatario             |
| amount             | Float     | Monto de la transacción               |
| transaction_date   | String    | Fecha de la transacción               |
| transaction_time   | String    | Hora de la transacción                |
| security_code      | String    | Código de seguridad                   |
| operation_number   | String    | Número de operación                   |
| image_filename     | String    | Nombre del archivo de imagen          |
| raw_analysis       | Text      | Análisis completo de Gemini           |
| created_at         | DateTime  | Fecha de creación del registro        |
| validation_status  | String    | Estado: pending/validated/rejected    |
| confidence_score   | Float     | Score de confianza (0-1)              |

### Cambiar a PostgreSQL

Para usar PostgreSQL en lugar de SQLite, actualiza `DATABASE_URL` en `.env`:

```
DATABASE_URL=postgresql://usuario:password@localhost/yape_validator
```

## Pruebas

### Probar con imagen de ejemplo

```bash
# Si tienes una imagen de constancia de Yape
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@mi_constancia_yape.jpg"
```

### Probar desde la documentación interactiva

1. Abre http://localhost:8000/docs
2. Expande el endpoint `POST /api/v1/upload`
3. Haz clic en "Try it out"
4. Sube una imagen
5. Haz clic en "Execute"

## Troubleshooting

### Error: "GEMINI_API_KEY no configurado"

Asegúrate de que el archivo `.env` existe y contiene tu API key:
```
GEMINI_API_KEY=tu_api_key_aqui
```

### Error al instalar dependencias

Actualiza pip:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Puerto 8000 ya en uso

Cambia el puerto en `.env`:
```
API_PORT=8080
```

## Seguridad

- Nunca compartas tu API key de Gemini
- El archivo `.env` está en `.gitignore` para evitar commits accidentales
- En producción, usa variables de entorno del sistema en lugar de archivos `.env`
- Considera agregar autenticación para endpoints sensibles

## Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Haz fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crea un Pull Request

## Soporte

Si encuentras algún problema o tienes preguntas, por favor abre un issue en el repositorio.
