"""Database configuration and session management for Eurokar system"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Diretório do banco de dados
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, "database")
os.makedirs(DB_DIR, exist_ok=True)

DB_PATH = os.path.join(DB_DIR, "eurokar.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_session():
    """Retorna uma nova sessão do banco de dados"""
    return SessionLocal()


def init_db():
    """Inicializa o banco de dados criando todas as tabelas"""
    # Importa os models para registrar as tabelas
    # Order matters: models referenced by string in relationships must be imported first
    from models import cliente, atendimento, peca, movimento_estoque  # noqa: F401
    Base.metadata.create_all(bind=engine)