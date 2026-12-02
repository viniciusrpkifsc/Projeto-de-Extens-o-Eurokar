"""Modelo de Atendimento e AtendimentoPeca pra Eurokar """

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database.db import Base


class StatusAtendimento(str, enum.Enum):
    """Status possíveis para um atendimento"""
    ABERTO = "ABERTO"
    EM_ANDAMENTO = "EM_ANDAMENTO"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"


class Atendimento(Base):
    """Modelo para atendimentos/serviços prestados"""
    __tablename__ = "atendimentos"

    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    status = Column(SQLEnum(StatusAtendimento), default=StatusAtendimento.ABERTO, nullable=False)
    descricao = Column(String(500), nullable=True)  # Descrição do serviço/defeito
    valor_mao_obra = Column(Float, default=0.0, nullable=False)
    valor_total = Column(Float, default=0.0, nullable=False)
    observacoes = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    concluido_at = Column(DateTime, nullable=True)

    # Relacionamentos
    cliente = relationship("Cliente", back_populates="atendimentos")
    pecas = relationship("AtendimentoPeca", back_populates="atendimento", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Atendimento(id={self.id}, cliente_id={self.cliente_id}, status='{self.status}', total={self.valor_total})>"


class AtendimentoPeca(Base):
    """Tabela associativa entre Atendimento e Peça - registra peças usadas no atendimento"""
    __tablename__ = "atendimento_pecas"

    id = Column(Integer, primary_key=True, index=True)
    atendimento_id = Column(Integer, ForeignKey("atendimentos.id"), nullable=False)
    peca_id = Column(Integer, ForeignKey("pecas.id"), nullable=False)
    quantidade = Column(Integer, default=1, nullable=False)
    preco_unitario_momento = Column(Float, default=0.0, nullable=False)  # Preço no momento do uso
    subtotal = Column(Float, default=0.0, nullable=False)

    # Relacionamentos
    atendimento = relationship("Atendimento", back_populates="pecas")
    peca = relationship("Peca", back_populates="atendimento_pecas")

    def __repr__(self):
        return f"<AtendimentoPeca(atendimento_id={self.atendimento_id}, peca_id={self.peca_id}, qtd={self.quantidade})>"