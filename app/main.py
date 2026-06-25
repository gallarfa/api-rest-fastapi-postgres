from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import List
import os

from . import models, schemas, crud
from .database import SessionLocal, engine, Base

# Crear las tablas en la base de datos al arrancar
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API REST con FastAPI, PostgreSQL y Docker",
    description="Trabajo Práctico para la Cátedra de Inteligencia Artificial - Resoluciones de Ejercicios",
    version="1.0.0"
)

# --- CONFIGURACIÓN DE SEGURIDAD (JWT) ---
# En un entorno de producción real, esto debería cargarse desde variables de entorno (.env)
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "b472e391a8e945c2f823180c558c42a2d48c08fb4f1a4e101f3535cfbb6543b1")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# OAuth2PasswordBearer buscará el token en la cabecera 'Authorization: Bearer <token>'
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# --- CONEXIÓN DE BASE DE DATOS (DEPENDENCY) ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- FUNCIONES AUXILIARES PARA JWT ---
def create_access_token(data: dict, expires_delta: timedelta = None):
    """Genera un token JWT firmado."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """
    Middleware / Dependencia para proteger rutas.
    Verifica que el JWT sea válido y que el usuario exista en la base de datos.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudieron validar las credenciales de acceso.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = schemas.TokenData(email=email)
    except JWTError:
        raise credentials_exception
        
    user = crud.get_user_by_email(db, email=token_data.email)
    if user is None:
        raise credentials_exception
    return user

# --- EXCEPCIONES PERSONALIZADAS (Ejercicio 3: Robustecer errores) ---
@app.exception_handler(IntegrityError)
def integrity_exception_handler(request, exc):
    """
    Captura errores de integridad de base de datos (ej: intentar insertar un email duplicado)
    y los expone como respuestas HTTP 400 amigables, en lugar de un error 500.
    """
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Error de Integridad: El correo electrónico ya se encuentra registrado en el sistema."
    )

# --- RUTAS DE LA API ---

@app.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Ejercicio 2: Endpoint para autenticarse.
    Recibe email (en el campo username) y password en formato form-data, verifica y retorna el JWT.
    """
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not crud.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/users/", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Crea un nuevo usuario en la base de datos (Registro Público).
    Verifica que el email no esté tomado y maneja excepciones de duplicación.
    """
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo electrónico ya está registrado."
        )
    return crud.create_user(db=db, user=user)

@app.get("/users/", response_model=List[schemas.User])
def read_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user) # Ejercicio 2: Ruta protegida con JWT
):
    """
    Obtiene la lista de usuarios.
    Ruta Protegida: Requiere token Bearer JWT válido.
    """
    users = crud.get_users(db, skip=skip, limit=limit)
    return users

@app.get("/users/{user_id}", response_model=schemas.User)
def read_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user) # Ejercicio 2: Ruta protegida con JWT
):
    """
    Obtiene un usuario por su ID de base de datos.
    Ruta Protegida: Requiere token Bearer JWT válido.
    """
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Usuario no encontrado en la base de datos."
        )
    return db_user

@app.put("/users/{user_id}", response_model=schemas.User)
def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Endpoint para editar un usuario (requiere token JWT)
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado para actualizar."
        )
    
    if user_update.email and user_update.email != db_user.email:
        email_check = crud.get_user_by_email(db, email=user_update.email)
        if email_check:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El correo electrónico ya está registrado por otro usuario."
            )
            
    return crud.update_user(db=db, user_id=user_id, user_update=user_update)

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Endpoint para eliminar un usuario (requiere token JWT)
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado para eliminar."
        )
    crud.delete_user(db=db, user_id=user_id)
    return None
