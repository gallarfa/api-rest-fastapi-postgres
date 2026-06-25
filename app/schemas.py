from pydantic import BaseModel, EmailStr
from typing import Optional

# Esquema base compartido para campos de usuario
class UserBase(BaseModel):
    name: str
    email: str
    # Ejercicio 1: Campo de edad agregado
    age: Optional[int] = None

# Esquema para crear un nuevo usuario (incluye la contraseña cruda)
class UserCreate(UserBase):
    password: str

# Esquema para actualizar campos de un usuario (todos opcionales)
class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None
    password: Optional[str] = None

# Esquema de salida para respuesta de la API (excluye contraseña por seguridad)
class User(UserBase):
    id: int

    class Config:
        # Compatible con Pydantic v1 (orm_mode) y Pydantic v2 (from_attributes)
        orm_mode = True
        from_attributes = True

# Ejercicio 2: Esquemas para manejo de JWT (Tokens)
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
