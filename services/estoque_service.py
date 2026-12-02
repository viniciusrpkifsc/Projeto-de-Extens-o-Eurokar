"""Serviço de estoque - regras de negócio para gestão de peças"""

import logging
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from models.peca import Peca
from models.movimento_estoque import MovimentoEstoque, TipoMovimento
from database.db import get_session

# Configuração de logging
logger = logging.getLogger(__name__)
if not logger.handlers:
    handler = logging.FileHandler('eurokar_errors.log', encoding='utf-8')
    handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
    logger.addHandler(handler)
    logger.setLevel(logging.ERROR)


class EstoqueService:
    """Serviço para operações de estoque"""

    def __init__(self, session: Session = None):
        self.session = session or get_session()

    def _commit_with_rollback(self) -> bool:
        """Commit com rollback automático em caso de erro. Retorna True se sucesso."""
        try:
            self.session.commit()
            return True
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Erro no banco de dados: {e}", exc_info=True)
            return False
        except Exception as e:
            self.session.rollback()
            logger.error(f"Erro inesperado: {e}", exc_info=True)
            return False

    # === CRUD Básico ===

    def listar_todas(self, apenas_baixo: bool = False, busca: str = "") -> List[Peca]:
        """Lista todas as peças, opcionalmente filtrando por estoque baixo ou busca"""
        query = self.session.query(Peca)

        if busca:
            query = query.filter(
                (Peca.codigo.ilike(f"%{busca}%")) |
                (Peca.nome.ilike(f"%{busca}%"))
            )

        if apenas_baixo:
            query = query.filter(Peca.quantidade_estoque <= Peca.quantidade_minima)

        return query.order_by(Peca.nome).all()

    def buscar_por_id(self, peca_id: int) -> Optional[Peca]:
        """Busca uma peça pelo ID"""
        return self.session.query(Peca).filter(Peca.id == peca_id).first()

    def buscar_por_codigo(self, codigo: str) -> Optional[Peca]:
        """Busca uma peça pelo código"""
        return self.session.query(Peca).filter(Peca.codigo == codigo).first()

    def criar(self, codigo: str, nome: str, quantidade_estoque: int = 0,
              quantidade_minima: int = 5, preco_unitario: float = 0.0,
              descricao: str = "", unidade: str = "UN") -> Peca:
        """Cria uma nova peça"""
        try:
            # Verifica se código já existe
            if self.buscar_por_codigo(codigo):
                raise ValueError(f"Código '{codigo}' já cadastrado")

            peca = Peca(
                codigo=codigo.upper(),
                nome=nome,
                descricao=descricao,
                quantidade_estoque=quantidade_estoque,
                quantidade_minima=quantidade_minima,
                preco_unitario=preco_unitario,
                unidade=unidade
            )
            self.session.add(peca)
            self.session.flush()

            # Registra movimento inicial se houver estoque
            if quantidade_estoque > 0:
                self._registrar_movimento(
                    peca.id, TipoMovimento.ENTRADA, quantidade_estoque,
                    0, quantidade_estoque, "Cadastro inicial"
                )

            if not self._commit_with_rollback():
                raise ValueError("Erro ao salvar peça no banco de dados")
            return peca
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao criar peça: {e}", exc_info=True)
            raise ValueError("Erro ao criar peça no banco de dados")

    def atualizar(self, peca_id: int, **kwargs) -> Optional[Peca]:
        """Atualiza dados de uma peça"""
        try:
            peca = self.buscar_por_id(peca_id)
            if not peca:
                return None

            # Não permite alterar código para um que já existe
            if 'codigo' in kwargs and kwargs['codigo'] != peca.codigo:
                if self.buscar_por_codigo(kwargs['codigo']):
                    raise ValueError(f"Código '{kwargs['codigo']}' já cadastrado")
                kwargs['codigo'] = kwargs['codigo'].upper()

            for key, value in kwargs.items():
                if hasattr(peca, key):
                    setattr(peca, key, value)

            if not self._commit_with_rollback():
                raise ValueError("Erro ao atualizar peça no banco de dados")
            return peca
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao atualizar peça: {e}", exc_info=True)
            raise ValueError("Erro ao atualizar peça no banco de dados")

    def excluir(self, peca_id: int) -> bool:
        """Exclui uma peça (apenas se não houver movimentações vinculadas)"""
        try:
            peca = self.buscar_por_id(peca_id)
            if not peca:
                return False

            # Verifica se há movimentações além do cadastro inicial
            movs = self.session.query(MovimentoEstoque).filter(
                MovimentoEstoque.peca_id == peca_id
            ).count()

            if movs > 1 or (movs == 1 and peca.quantidade_estoque > 0):
                raise ValueError("Não é possível excluir peça com histórico de movimentações")

            self.session.delete(peca)
            if not self._commit_with_rollback():
                raise ValueError("Erro ao excluir peça no banco de dados")
            return True
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao excluir peça: {e}", exc_info=True)
            raise ValueError("Erro ao excluir peça no banco de dados")

    # === Movimentações de Estoque ===

    def entrada(self, peca_id: int, quantidade: int, motivo: str = "Entrada manual",
                referencia_id: int = None) -> Tuple[Peca, MovimentoEstoque]:
        """Registra entrada de peças no estoque"""
        try:
            if quantidade <= 0:
                raise ValueError("Quantidade deve ser maior que zero")

            peca = self.buscar_por_id(peca_id)
            if not peca:
                raise ValueError("Peça não encontrada")

            qtd_anterior = peca.quantidade_estoque
            peca.quantidade_estoque += quantidade
            qtd_posterior = peca.quantidade_estoque

            movimento = self._registrar_movimento(
                peca_id, TipoMovimento.ENTRADA, quantidade,
                qtd_anterior, qtd_posterior, motivo, referencia_id
            )

            if not self._commit_with_rollback():
                raise ValueError("Erro ao registrar entrada no banco de dados")
            return peca, movimento
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao registrar entrada: {e}", exc_info=True)
            raise ValueError("Erro ao registrar entrada no banco de dados")

    def saida(self, peca_id: int, quantidade: int, motivo: str = "Saída manual",
              referencia_id: int = None) -> Tuple[Peca, MovimentoEstoque]:
        """Registra saída de peças do estoque"""
        try:
            if quantidade <= 0:
                raise ValueError("Quantidade deve ser maior que zero")

            peca = self.buscar_por_id(peca_id)
            if not peca:
                raise ValueError("Peça não encontrada")

            if peca.quantidade_estoque < quantidade:
                raise ValueError(f"Estoque insuficiente. Disponível: {peca.quantidade_estoque}")

            qtd_anterior = peca.quantidade_estoque
            peca.quantidade_estoque -= quantidade
            qtd_posterior = peca.quantidade_estoque

            movimento = self._registrar_movimento(
                peca_id, TipoMovimento.SAIDA, quantidade,
                qtd_anterior, qtd_posterior, motivo, referencia_id
            )

            if not self._commit_with_rollback():
                raise ValueError("Erro ao registrar saída no banco de dados")
            return peca, movimento
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao registrar saída: {e}", exc_info=True)
            raise ValueError("Erro ao registrar saída no banco de dados")

    def ajustar(self, peca_id: int, nova_quantidade: int, motivo: str = "Ajuste manual") -> Tuple[Peca, MovimentoEstoque]:
        """Ajusta o estoque para uma quantidade específica"""
        try:
            if nova_quantidade < 0:
                raise ValueError("Quantidade não pode ser negativa")

            peca = self.buscar_por_id(peca_id)
            if not peca:
                raise ValueError("Peça não encontrada")

            qtd_anterior = peca.quantidade_estoque
            diferenca = nova_quantidade - qtd_anterior

            if diferenca == 0:
                return peca, None

            peca.quantidade_estoque = nova_quantidade

            tipo = TipoMovimento.ENTRADA if diferenca > 0 else TipoMovimento.SAIDA
            movimento = self._registrar_movimento(
                peca_id, tipo, abs(diferenca),
                qtd_anterior, nova_quantidade, motivo
            )

            if not self._commit_with_rollback():
                raise ValueError("Erro ao ajustar estoque no banco de dados")
            return peca, movimento
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao ajustar estoque: {e}", exc_info=True)
            raise ValueError("Erro ao ajustar estoque no banco de dados")

    def _registrar_movimento(self, peca_id: int, tipo: TipoMovimento, quantidade: int,
                             qtd_anterior: int, qtd_posterior: int,
                             motivo: str, referencia_id: int = None) -> MovimentoEstoque:
        """Registra um movimento de estoque"""
        movimento = MovimentoEstoque(
            peca_id=peca_id,
            tipo=tipo,
            quantidade=quantidade,
            quantidade_anterior=qtd_anterior,
            quantidade_posterior=qtd_posterior,
            motivo=motivo,
            referencia_id=referencia_id
        )
        self.session.add(movimento)
        self.session.flush()
        return movimento

    def get_historico(self, peca_id: int, limite: int = 50) -> List[MovimentoEstoque]:
        """Retorna histórico de movimentações de uma peça"""
        return self.session.query(MovimentoEstoque).filter(
            MovimentoEstoque.peca_id == peca_id
        ).order_by(MovimentoEstoque.created_at.desc()).limit(limite).all()

    def get_pecas_mais_usadas(self, limite: int = 10) -> List[Tuple[Peca, int]]:
        """Retorna as peças mais utilizadas (baseado em saídas)"""
        from sqlalchemy import func
        resultados = self.session.query(
            Peca, func.sum(MovimentoEstoque.quantidade).label('total_saidas')
        ).join(MovimentoEstoque).filter(
            MovimentoEstoque.tipo == TipoMovimento.SAIDA
        ).group_by(Peca.id).order_by(
            func.sum(MovimentoEstoque.quantidade).desc()
        ).limit(limite).all()

        return [(peca, int(total)) for peca, total in resultados]

    def get_alertas_estoque_baixo(self) -> List[Peca]:
        """Retorna peças com estoque abaixo do mínimo"""
        return self.session.query(Peca).filter(
            Peca.quantidade_estoque <= Peca.quantidade_minima
        ).order_by(Peca.quantidade_estoque).all()