"""Peça model for Eurokar system"""

from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database.db import Base


class Peca(Base):
    """Modelo para peças com controle de estoque"""
    __tablename__ = "pecas"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(20), unique=True, nullable=False, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(String(255), nullable=True)
    quantidade_estoque = Column(Integer, default=0, nullable=False)
    quantidade_minima = Column(Integer, default=5, nullable=False)
    preco_unitario = Column(Float, default=0.0, nullable=False)
    unidade = Column(String(10), default="UN", nullable=False)  # UN, KG, M, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relacionamentos - use string references to avoid circular imports
    atendimento_pecas = relationship("AtendimentoPeca", back_populates="peca", cascade="all, delete-orphan")
    movimentos_estoque = relationship("MovimentoEstoque", back_populates="peca", cascade="all, delete-orphan")

    @property
    def estoque_baixo(self) -> bool:
        """Verifica se o estoque está abaixo do mínimo"""
        return self.quantidade_estoque <= self.quantidade_minima

    def __repr__(self):
        return f"<Peca(id={self.id}, codigo='{self.codigo}', nome='{self.nome}', estoque={self.quantidade_estoque})>"