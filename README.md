# 🚀 API REST con FastAPI, PostgreSQL y Docker (TP Clase Final)

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-13-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

Esta es una implementación profesional de una **API REST** robusta y segura diseñada para la gestión de usuarios, desarrollada como proyecto académico para la cátedra de **Inteligencia Artificial Aplicada al Desarrollo de Software**.

El proyecto demuestra la integración de tecnologías modernas de desarrollo backend, patrones de arquitectura limpia, contenedorización multilapa y resolución de requisitos de negocio avanzados (autenticación JWT, extensión de modelos y manejo de excepciones de nivel empresarial).

---

## ✨ Características y Ejercicios Resueltos

El sistema resuelve tres problemáticas de desarrollo propuestas:

### 1️⃣ Ejercicio 1: Extensión del Modelo de Datos (Campo `age`)
- Se extendió el modelo relacional agregando el campo `age` (edad) como tipo entero en la tabla `users` de **PostgreSQL**.
- Se actualizaron los esquemas de validación de **Pydantic** (`UserCreate` y `User`) para soportar de manera opcional el campo, y se modificó la lógica **CRUD** para persistirlo y retornarlo de forma consistente.

### 2️⃣ Ejercicio 2: Autenticación Segura mediante JWT (JSON Web Tokens)
- **Cifrado de Contraseñas:** Las claves de usuario se almacenan de forma segura utilizando hashes criptográficos de **bcrypt** generados por la librería `passlib`.
- **Ruta de Autenticación (`/token`):** Endpoint público de login que valida las credenciales y devuelve un token JWT firmado mediante algoritmo `HS256` y una clave secreta local.
- **Rutas Protegidas:** Los endpoints de lectura (`GET /users/` y `GET /users/{user_id}`) requieren un token JWT en las cabeceras HTTP (`Authorization: Bearer <token>`). Se implementó un middleware de dependencia (`get_current_user`) que valida el estado de la firma y expiración del token en tiempo de ejecución.

### 3️⃣ Ejercicio 3: Manejo Robustecido de Errores y Excepciones
- Se implementó un controlador de excepciones global (`@app.exception_handler`) que intercepta errores de integridad de base de datos (`IntegrityError` de SQLAlchemy).
- Si un cliente intenta registrar un correo electrónico duplicado (violación del índice único de PostgreSQL), el sistema captura el error y retorna una respuesta limpia con código **HTTP 400 Bad Request** detallando el problema en formato JSON, en lugar de un fallo 500 confuso e inseguro.

---

## 🛠️ Tecnologías y Dependencias

- **FastAPI:** Framework web moderno de alto rendimiento para APIs con Python.
- **Uvicorn:** Servidor ASGI rápido para ejecutar la aplicación de FastAPI.
- **SQLAlchemy:** ORM (Object-Relational Mapping) de Python para abstraer consultas SQL.
- **Psycopg2-binary:** Adaptador de base de datos PostgreSQL para Python.
- **Pydantic (v1/v2):** Validación de tipos de datos estáticos y definición de esquemas.
- **python-jose:** Creación, codificación y decodificación de firmas JWT.
- **passlib (con bcrypt):** Utilidades de hashing y verificación de contraseñas.

---

## 📁 Estructura del Repositorio

```text
api_rest_fastapi_postgres/
├── app/
│   ├── __init__.py      # Declaración del paquete app.
│   ├── database.py      # Configuración del ORM SQLAlchemy y motor de conexión.
│   ├── models.py        # Esquemas de tablas de base de datos relacionales.
│   ├── schemas.py       # Esquemas de Pydantic de entrada, salida y seguridad.
│   ├── crud.py          # Lógica de persistencia, consulta y cifrado de claves.
│   └── main.py          # Punto de entrada de FastAPI, rutas y exception handlers.
│
├── .env                 # Variables de entorno con credenciales de base de datos.
├── Dockerfile           # Instrucciones de compilación de la imagen de FastAPI.
├── docker-compose.yml   # Definición y mapeo de servicios de App y Base de Datos.
├── requirements.txt     # Listado de dependencias de empaquetado de Python.
└── README.md            # Documentación del repositorio (este archivo).
```

---

## ⚙️ Configuración y Despliegue con Docker

El proyecto está completamente Dockerizado y automatizado con **Docker Compose**, lo que simplifica su arranque sin requerir instalaciones previas de Python o PostgreSQL de forma local.

### 📋 Requisitos Previos
- Tener instalado [Docker Desktop](https://www.docker.com/products/docker-desktop/) (disponible para Windows, macOS y Linux).

### 🚀 Lanzamiento de los Servicios
1. Abre tu terminal en el directorio raíz del proyecto.
2. Ejecuta el comando de construcción y arranque:
   ```bash
   docker-compose up --build
   ```
3. Docker descargará las imágenes oficiales de PostgreSQL 13 y Python 3.9, construirá la imagen del backend local, configurará la red privada compartida y levantará ambos servicios.
4. Podrás ver la salida de la inicialización de la base de datos en pantalla y la confirmación de Uvicorn indicando que la API está corriendo en `http://localhost:8000`.

---

## 📖 Interactuando con la API (Documentación OpenAPI)

FastAPI genera automáticamente un panel Swagger interactivo.
1. Abre tu navegador e ingresa a: **`http://localhost:8000/docs`**
2. **Registro de Usuario (Público):** Realiza una solicitud `POST` a `/users/` enviando el JSON de registro:
   ```json
   {
     "name": "Fernando Gallardo",
     "email": "fernando@correo.com",
     "age": 25,
     "password": "mi_clave_secreta"
   }
   ```
3. **Autenticación / Login (Público):** Realiza una solicitud `POST` a `/token` ingresando tus credenciales de registro. La API te responderá con un token JWT:
   ```json
   {
     "access_token": "eyJhbGciOiJIUzI1...",
     "token_type": "bearer"
   }
   ```
4. **Acceso a Rutas Protegidas:** Haz clic en el botón de **"Authorize"** en la parte superior derecha de Swagger, copia tu token e insértalo. A partir de allí, podrás realizar peticiones exitosas a `GET /users/` y `GET /users/{user_id}`, así como peticiones `PUT /users/{user_id}` (editar datos o clave de usuario) y `DELETE /users/{user_id}` (quitar/eliminar usuario) con protección de autenticación.
