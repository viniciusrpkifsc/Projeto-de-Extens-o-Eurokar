"""Cliente model for Eurokar system"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database.db import Base


class Cliente(Base):
    """Modelo para clientes e seus veículos"""
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    telefone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    endereco = Column(String(200), nullable=True)
    # Dados do veículo
    veiculo_marca = Column(String(50), nullable=True)
    veiculo_modelo = Column(String(50), nullable=True)
    veiculo_ano = Column(Integer, nullable=True)
    veiculo_placa = Column(String(10), nullable=True, unique=True)
    veiculo_cor = Column(String(30), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relacionamentos
    atendimentos = relationship("Atendimento", back_populates="cliente", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Cliente(id={self.id}, nome='{self.nome}', veiculo='{self.veiculo_marca} {self.veiculo_modelo}')>"