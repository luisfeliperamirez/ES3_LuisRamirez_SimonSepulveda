# Tienda de Cómics - Catálogo y Reservas

Aplicación Django para gestionar editoriales y cómics, crear cuentas de usuario,
realizar reservas y consultar el catálogo y las reservas mediante una API REST.

## Integrantes

- Luis-Felipe Ramírez
- Simón Sepúlveda

## URL pública

https://es3-luisramirez-simonsepulveda-e1v7.onrender.com

Repositorio: https://github.com/luisfeliperamirez/ES3_LuisRamirez_SimonSepulveda

## Ejecución local

### Programas requeridos

- Python 3
- Git

### 1. Clonar el repositorio

```powershell
git clone https://github.com/luisfeliperamirez/ES3_LuisRamirez_SimonSepulveda.git
cd ES3_LuisRamirez_SimonSepulveda
```

### 2. Crear y activar el entorno virtual

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Instalar las dependencias

```powershell
pip install -r requirements.txt
```

### 4. Configurar las variables de entorno

Copie `.env.example` como `.env` y configure una clave secreta propia:

```text
DEBUG=True
SECRET_KEY=cambiar-por-una-clave-segura
PORT=8000
DATABASE_URL=sqlite:///db.sqlite3
```

No suba el archivo `.env` al repositorio. El archivo está excluido por `.gitignore`.

### 5. Preparar la base de datos

```powershell
python manage.py migrate
```

### 6. Ejecutar el servidor

```powershell
python manage.py runserver
```

Abra http://127.0.0.1:8000/. El panel de administración está en
http://127.0.0.1:8000/admin/.

## Usuarios de prueba

La siguiente tabla corresponde a los usuarios solicitados para el entorno publicado
y puede usarse también cuando estos datos estén cargados en el servidor de prueba:

| Usuario | Contraseña | Grupo | Staff | Superusuario |
|---|---|---|---|---|
| `admin` | `Inacap.2026` | Ninguno | Sí | Sí |
| `tienda` | `Inacap.2026` | Tienda | Sí | No |
| `cliente1` | `Inacap.2026` | Ninguno | No | No |
| `cliente2` | `Inacap.2026` | Ninguno | No | No |

## Rutas del sitio

| Método | Ruta | Acceso |
|---|---|---|
| GET | `/` | Público |
| GET | `/registro/` | Público |
| GET/POST | `/login/` | Público |
| POST | `/logout/` | Sesión iniciada |
| GET | `/comic/<id>/` | Público |
| GET/POST | `/comic/<id>/comprar/` | Sesión iniciada |
| GET | `/reservas/` | Sesión iniciada; solo reservas propias |
| GET | `/reserva/<codigo>/comprobante/` | Sesión iniciada; solo comprobante propio |
| GET | `/admin/` | Personal |

## API REST

Las rutas públicas no requieren autenticación. Las rutas privadas requieren un
token JWT en la cabecera `Authorization: Bearer <access>`.

| Método | Ruta | Token | Ejemplo de petición |
|---|---|---|---|
| POST | `/api/token/` | No | `curl -X POST http://127.0.0.1:8000/api/token/ -H "Content-Type: application/json" -d "{\"username\":\"cliente1\",\"password\":\"Inacap.2026\"}"` |
| POST | `/api/token/refresh/` | No | `curl -X POST http://127.0.0.1:8000/api/token/refresh/ -H "Content-Type: application/json" -d "{\"refresh\":\"<refresh>\"}"` |
| POST | `/api/token/verify/` | No | `curl -X POST http://127.0.0.1:8000/api/token/verify/ -H "Content-Type: application/json" -d "{\"token\":\"<access>\"}"` |
| GET | `/api/editoriales/` | No | `curl http://127.0.0.1:8000/api/editoriales/` |
| GET | `/api/comics/` | No | `curl http://127.0.0.1:8000/api/comics/` |
| GET | `/api/comics/?editorial=2&buscar=batman` | No | `curl "http://127.0.0.1:8000/api/comics/?editorial=2&buscar=batman"` |
| GET | `/api/comics/<id>/` | No | `curl http://127.0.0.1:8000/api/comics/1/` |
| GET | `/api/reservas/` | Sí | `curl -H "Authorization: Bearer <access>" http://127.0.0.1:8000/api/reservas/` |
| GET | `/api/reservas/<id>/` | Sí | `curl -H "Authorization: Bearer <access>" http://127.0.0.1:8000/api/reservas/1/` |
| POST | `/api/reservas/` | Sí | `curl -X POST http://127.0.0.1:8000/api/reservas/ -H "Authorization: Bearer <access>" -H "Content-Type: application/json" -d "{\"comic\":1,\"rut\":\"12.345.678-5\",\"cantidad_ejemplares\":1}"` |
| PATCH | `/api/comics/<id>/` | Sí, staff | `curl -X PATCH http://127.0.0.1:8000/api/comics/1/ -H "Authorization: Bearer <access>" -H "Content-Type: application/json" -d "{\"precio\":15990,\"stock\":10,\"disponible\":true}"` |

Las rutas públicas rechazan métodos de escritura sin autenticación. Las rutas
privadas responden `401` sin token válido, la modificación por una cuenta no staff
responde `403` y las solicitudes de eliminación responden `405`.
