from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Carga de credenciales desde variables de entorno con valores por defecto
USER = os.getenv('USER', 'micode')
PASSWORD = os.getenv('PASSWORD', 'mipass')
DATABASE = os.getenv('DATABASE', 'Userdb')
DB_HOST = os.getenv('DB_HOST', 'db') # 'db' es el nombre del servicio en docker-compose

DATABASE_URL = f"postgresql://{USER}:{PASSWORD}@{DB_HOST}:5432/{DATABASE}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
