from sqlalchemy.orm import Session
from passlib.context import CryptContext
from . import models, schemas

# Configuración del contexto de cifrado para contraseñas usando bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """Retorna la contraseña cifrada (hash)."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica si la contraseña ingresada coincide con la guardada."""
    return pwd_context.verify(plain_password, hashed_password)

def get_user(db: Session, user_id: int):
    """Busca un usuario por su ID."""
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    """Busca un usuario por su correo electrónico."""
    return db.query(models.User).filter(models.User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    """Lista los usuarios de la base de datos con paginación."""
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    """
    Ejercicio 2: Crea un usuario cifrando su contraseña.
    Ejercicio 1: Guarda el campo edad (age).
    """
    hashed_password = get_password_hash(user.password)
    
    db_user = models.User(
        name=user.name, 
        email=user.email, 
        age=user.age, 
        hashed_password=hashed_password
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate):
    # Actualizar los datos del usuario y encriptar la contraseña si la cambia
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    # Obtener solo los datos que se enviaron en la petición
    update_data = user_update.dict(exclude_unset=True) if hasattr(user_update, "dict") else user_update.model_dump(exclude_unset=True)
    
    if "password" in update_data and update_data["password"]:
        db_user.hashed_password = get_password_hash(update_data["password"])
        del update_data["password"]
        
    for key, value in update_data.items():
        setattr(db_user, key, value)
        
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    # Eliminar un usuario por su ID
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    db.delete(db_user)
    db.commit()
    return db_user
