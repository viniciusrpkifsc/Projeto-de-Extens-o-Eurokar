"""MovimentoEstoque model for Eurokar system"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database.db import Base


class TipoMovimento(str, enum.Enum):
    """Tipos de movimento de estoque"""
    ENTRADA = "ENTRADA"
    SAIDA = "SAIDA"
    AJUSTE = "AJUSTE"


class MovimentoEstoque(Base):
    """Histórico de movimentações de estoque para auditoria e relatórios"""
    __tablename__ = "movimentos_estoque"

    id = Column(Integer, primary_key=True, index=True)
    peca_id = Column(Integer, ForeignKey("pecas.id"), nullable=False)
    tipo = Column(SQLEnum(TipoMovimento), nullable=False)
    quantidade = Column(Integer, nullable=False)
    quantidade_anterior = Column(Integer, nullable=False)
    quantidade_posterior = Column(Integer, nullable=False)
    motivo = Column(String(100), nullable=True)  # Ex: "Compra", "Venda", "Ajuste manual", "Atendimento #123"
    referencia_id = Column(Integer, nullable=True)  # ID do atendimento, se aplicável
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    peca = relationship("Peca", back_populates="movimentos_estoque")

    def __repr__(self):
        return f"<MovimentoEstoque(id={self.id}, peca_id={self.peca_id}, tipo='{self.tipo}', qtd={self.quantidade})>"