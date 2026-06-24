from sqlalchemy import Column, Integer, String
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    
    # Ejercicio 1: Modificación del Modelo - Campo 'age' (Edad)
    age = Column(Integer, nullable=True)
    
    # Ejercicio 2: Autenticación - Campo para guardar la contraseña cifrada
    hashed_password = Column(String, nullable=False)
