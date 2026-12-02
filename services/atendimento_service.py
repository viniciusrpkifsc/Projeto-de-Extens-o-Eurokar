"""Serviço de atendimentos - regras de negócio para gestão de serviços"""

import logging
from typing import List, Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from models.cliente import Cliente
from models.atendimento import Atendimento, AtendimentoPeca, StatusAtendimento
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


class AtendimentoService:
    """Serviço para operações de atendimentos/serviços"""

    def __init__(self, session: Session = None):
        self.session = session or get_session()
        # Importa aqui para evitar import circular
        from services.estoque_service import EstoqueService
        self.estoque_service = EstoqueService(self.session)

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

    # === Clientes ===

    def listar_clientes(self, busca: str = "") -> List[Cliente]:
        """Lista todos os clientes, opcionalmente filtrando por busca"""
        query = self.session.query(Cliente)

        if busca:
            query = query.filter(
                (Cliente.nome.ilike(f"%{busca}%")) |
                (Cliente.veiculo_placa.ilike(f"%{busca}%")) |
                (Cliente.telefone.ilike(f"%{busca}%"))
            )

        return query.order_by(Cliente.nome).all()

    def buscar_cliente_por_id(self, cliente_id: int) -> Optional[Cliente]:
        """Busca cliente por ID"""
        return self.session.query(Cliente).filter(Cliente.id == cliente_id).first()

    def criar_cliente(self, nome: str, telefone: str = "", email: str = "",
                      endereco: str = "", veiculo_marca: str = "",
                      veiculo_modelo: str = "", veiculo_ano: int = None,
                      veiculo_placa: str = "", veiculo_cor: str = "") -> Cliente:
        """Cria um novo cliente"""
        try:
            cliente = Cliente(
                nome=nome,
                telefone=telefone,
                email=email,
                endereco=endereco,
                veiculo_marca=veiculo_marca,
                veiculo_modelo=veiculo_modelo,
                veiculo_ano=veiculo_ano,
                veiculo_placa=veiculo_placa.upper() if veiculo_placa else "",
                veiculo_cor=veiculo_cor
            )
            self.session.add(cliente)
            if not self._commit_with_rollback():
                raise ValueError("Erro ao salvar cliente no banco de dados")
            return cliente
        except SQLAlchemyError as e:
            logger.error(f"Erro ao criar cliente: {e}", exc_info=True)
            raise ValueError("Erro ao criar cliente no banco de dados")

    def atualizar_cliente(self, cliente_id: int, **kwargs) -> Optional[Cliente]:
        """Atualiza dados de um cliente"""
        try:
            cliente = self.buscar_cliente_por_id(cliente_id)
            if not cliente:
                return None

            if 'veiculo_placa' in kwargs and kwargs['veiculo_placa']:
                kwargs['veiculo_placa'] = kwargs['veiculo_placa'].upper()

            for key, value in kwargs.items():
                if hasattr(cliente, key):
                    setattr(cliente, key, value)

            if not self._commit_with_rollback():
                raise ValueError("Erro ao atualizar cliente no banco de dados")
            return cliente
        except SQLAlchemyError as e:
            logger.error(f"Erro ao atualizar cliente: {e}", exc_info=True)
            raise ValueError("Erro ao atualizar cliente no banco de dados")

    # === Atendimentos ===

    def listar_atendimentos(self, status: StatusAtendimento = None,
                            cliente_id: int = None, busca: str = "") -> List[Atendimento]:
        """Lista atendimentos com filtros opcionais"""
        query = self.session.query(Atendimento).join(Cliente)

        if status:
            query = query.filter(Atendimento.status == status)

        if cliente_id:
            query = query.filter(Atendimento.cliente_id == cliente_id)

        if busca:
            query = query.filter(
                (Atendimento.id.ilike(f"%{busca}%")) |
                (Cliente.nome.ilike(f"%{busca}%")) |
                (Cliente.veiculo_placa.ilike(f"%{busca}%")) |
                (Atendimento.descricao.ilike(f"%{busca}%"))
            )

        return query.order_by(Atendimento.created_at.desc()).all()

    def buscar_atendimento_por_id(self, atendimento_id: int) -> Optional[Atendimento]:
        """Busca atendimento por ID"""
        return self.session.query(Atendimento).filter(Atendimento.id == atendimento_id).first()

    def criar_atendimento(self, cliente_id: int, descricao: str = "",
                          valor_mao_obra: float = 0.0) -> Atendimento:
        """Cria um novo atendimento"""
        try:
            cliente = self.buscar_cliente_por_id(cliente_id)
            if not cliente:
                raise ValueError("Cliente não encontrado")

            atendimento = Atendimento(
                cliente_id=cliente_id,
                status=StatusAtendimento.ABERTO,
                descricao=descricao,
                valor_mao_obra=valor_mao_obra,
                valor_total=valor_mao_obra  # Inicialmente só mão de obra
            )
            self.session.add(atendimento)
            if not self._commit_with_rollback():
                raise ValueError("Erro ao salvar atendimento no banco de dados")
            return atendimento
        except SQLAlchemyError as e:
            logger.error(f"Erro ao criar atendimento: {e}", exc_info=True)
            raise ValueError("Erro ao criar atendimento no banco de dados")

    def adicionar_peca(self, atendimento_id: int, peca_id: int,
                       quantidade: int) -> AtendimentoPeca:
        """Adiciona uma peça ao atendimento"""
        if quantidade <= 0:
            raise ValueError("Quantidade deve ser maior que zero")

        try:
            atendimento = self.buscar_atendimento_por_id(atendimento_id)
            if not atendimento:
                raise ValueError("Atendimento não encontrado")

            if atendimento.status in [StatusAtendimento.CONCLUIDO, StatusAtendimento.CANCELADO]:
                raise ValueError("Não é possível alterar atendimento concluído ou cancelado")

            peca = self.estoque_service.buscar_por_id(peca_id)
            if not peca:
                raise ValueError("Peça não encontrada")

            if peca.quantidade_estoque < quantidade:
                raise ValueError(f"Estoque insuficiente. Disponível: {peca.quantidade_estoque}")

            # Verifica se a peça já está no atendimento
            ap_existente = self.session.query(AtendimentoPeca).filter(
                AtendimentoPeca.atendimento_id == atendimento_id,
                AtendimentoPeca.peca_id == peca_id
            ).first()

            if ap_existente:
                nova_qtd = ap_existente.quantidade + quantidade
                if peca.quantidade_estoque < nova_qtd:
                    raise ValueError(f"Estoque insuficiente para quantidade total. Disponível: {peca.quantidade_estoque}")
                ap_existente.quantidade = nova_qtd
                ap_existente.subtotal = nova_qtd * ap_existente.preco_unitario_momento
                ap = ap_existente
            else:
                # Usa o preço atual da peça
                ap = AtendimentoPeca(
                    atendimento_id=atendimento_id,
                    peca_id=peca_id,
                    quantidade=quantidade,
                    preco_unitario_momento=peca.preco_unitario,
                    subtotal=quantidade * peca.preco_unitario
                )
                self.session.add(ap)

            self._recalcular_total(atendimento_id)
            if not self._commit_with_rollback():
                raise ValueError("Erro ao adicionar peça ao atendimento")
            return ap
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao adicionar peça: {e}", exc_info=True)
            raise ValueError("Erro ao adicionar peça no banco de dados")

    def remover_peca(self, atendimento_id: int, peca_id: int) -> bool:
        """Remove uma peça do atendimento"""
        try:
            atendimento = self.buscar_atendimento_por_id(atendimento_id)
            if not atendimento:
                raise ValueError("Atendimento não encontrado")

            if atendimento.status in [StatusAtendimento.CONCLUIDO, StatusAtendimento.CANCELADO]:
                raise ValueError("Não é possível alterar atendimento concluído ou cancelado")

            ap = self.session.query(AtendimentoPeca).filter(
                AtendimentoPeca.atendimento_id == atendimento_id,
                AtendimentoPeca.peca_id == peca_id
            ).first()

            if not ap:
                return False

            self.session.delete(ap)
            self._recalcular_total(atendimento_id)
            if not self._commit_with_rollback():
                raise ValueError("Erro ao remover peça do atendimento")
            return True
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao remover peça: {e}", exc_info=True)
            raise ValueError("Erro ao remover peça no banco de dados")

    def atualizar_quantidade_peca(self, atendimento_id: int, peca_id: int, nova_quantidade: int) -> AtendimentoPeca:
        """
        Atualiza a quantidade de uma peça no atendimento de forma atômica.
        Substitui o padrão remove+add por um único UPDATE na mesma transação.
        """
        if nova_quantidade <= 0:
            raise ValueError("Quantidade deve ser maior que zero")

        try:
            atendimento = self.buscar_atendimento_por_id(atendimento_id)
            if not atendimento:
                raise ValueError("Atendimento não encontrado")

            if atendimento.status in [StatusAtendimento.CONCLUIDO, StatusAtendimento.CANCELADO]:
                raise ValueError("Não é possível alterar atendimento concluído ou cancelado")

            ap = self.session.query(AtendimentoPeca).filter(
                AtendimentoPeca.atendimento_id == atendimento_id,
                AtendimentoPeca.peca_id == peca_id
            ).first()

            if not ap:
                raise ValueError("Peça não encontrada no atendimento")

            peca = self.estoque_service.buscar_por_id(peca_id)
            if not peca:
                raise ValueError("Peça não encontrada")

            # Verifica estoque disponível (estoque atual + quantidade já no atendimento)
            estoque_disponivel = peca.quantidade_estoque + ap.quantidade
            if estoque_disponivel < nova_quantidade:
                raise ValueError(f"Estoque insuficiente. Disponível: {estoque_disponivel}")

            # Atualiza quantidade e subtotal atomicamente
            ap.quantidade = nova_quantidade
            ap.subtotal = nova_quantidade * ap.preco_unitario_momento

            self._recalcular_total(atendimento_id)
            if not self._commit_with_rollback():
                raise ValueError("Erro ao atualizar quantidade da peça")
            return ap
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao atualizar quantidade da peça: {e}", exc_info=True)
            raise ValueError("Erro ao atualizar quantidade da peça no banco de dados")

    def atualizar_mao_obra(self, atendimento_id: int, valor: float) -> Atendimento:
        """Atualiza o valor da mão de obra"""
        try:
            if valor < 0:
                raise ValueError("Valor não pode ser negativo")

            atendimento = self.buscar_atendimento_por_id(atendimento_id)
            if not atendimento:
                raise ValueError("Atendimento não encontrado")

            atendimento.valor_mao_obra = valor
            self._recalcular_total(atendimento_id)
            if not self._commit_with_rollback():
                raise ValueError("Erro ao atualizar mão de obra")
            return atendimento
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao atualizar mão de obra: {e}", exc_info=True)
            raise ValueError("Erro ao atualizar mão de obra no banco de dados")

    def _recalcular_total(self, atendimento_id: int):
        """Recalcula o valor total do atendimento"""
        # Flush para garantir que as peças adicionadas estejam visíveis na query
        self.session.flush()
        atendimento = self.buscar_atendimento_por_id(atendimento_id)
        if not atendimento:
            return

        total_pecas = sum(ap.subtotal for ap in atendimento.pecas)
        atendimento.valor_total = atendimento.valor_mao_obra + total_pecas

    def concluir_atendimento(self, atendimento_id: int, observacoes: str = "") -> Atendimento:
        """Conclui o atendimento e dá baixa no estoque"""
        try:
            atendimento = self.buscar_atendimento_por_id(atendimento_id)
            if not atendimento:
                raise ValueError("Atendimento não encontrado")

            if atendimento.status == StatusAtendimento.CONCLUIDO:
                raise ValueError("Atendimento já está concluído")

            if atendimento.status == StatusAtendimento.CANCELADO:
                raise ValueError("Não é possível concluir atendimento cancelado")

            # Verifica estoque para todas as peças
            for ap in atendimento.pecas:
                peca = self.estoque_service.buscar_por_id(ap.peca_id)
                if peca.quantidade_estoque < ap.quantidade:
                    raise ValueError(f"Estoque insuficiente para '{peca.nome}'. Disponível: {peca.quantidade_estoque}")

            # Dá baixa no estoque
            for ap in atendimento.pecas:
                self.estoque_service.saida(
                    ap.peca_id, ap.quantidade,
                    f"Atendimento #{atendimento_id}",
                    referencia_id=atendimento_id
                )

            atendimento.status = StatusAtendimento.CONCLUIDO
            atendimento.concluido_at = datetime.utcnow()
            if observacoes:
                atendimento.observacoes = observacoes

            if not self._commit_with_rollback():
                raise ValueError("Erro ao concluir atendimento")
            return atendimento
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao concluir atendimento: {e}", exc_info=True)
            raise ValueError("Erro ao concluir atendimento no banco de dados")

    def cancelar_atendimento(self, atendimento_id: int) -> Atendimento:
        """Cancela um atendimento"""
        try:
            atendimento = self.buscar_atendimento_por_id(atendimento_id)
            if not atendimento:
                raise ValueError("Atendimento não encontrado")

            if atendimento.status == StatusAtendimento.CONCLUIDO:
                raise ValueError("Não é possível cancelar atendimento já concluído")

            atendimento.status = StatusAtendimento.CANCELADO
            if not self._commit_with_rollback():
                raise ValueError("Erro ao cancelar atendimento")
            return atendimento
        except ValueError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Erro ao cancelar atendimento: {e}", exc_info=True)
            raise ValueError("Erro ao cancelar atendimento no banco de dados")

    def get_dados_recibo(self, atendimento_id: int) -> dict:
        """Retorna todos os dados necessários para gerar o recibo"""
        atendimento = self.buscar_atendimento_por_id(atendimento_id)
        if not atendimento:
            raise ValueError("Atendimento não encontrado")

        cliente = self.buscar_cliente_por_id(atendimento.cliente_id)

        pecas_data = []
        for ap in atendimento.pecas:
            pecas_data.append({
                'codigo': ap.peca.codigo,
                'nome': ap.peca.nome,
                'quantidade': ap.quantidade,
                'preco_unitario': ap.preco_unitario_momento,
                'subtotal': ap.subtotal
            })

        return {
            'atendimento': {
                'id': atendimento.id,
                'created_at': atendimento.created_at,
                'concluido_at': atendimento.concluido_at,
                'descricao': atendimento.descricao,
                'valor_mao_obra': atendimento.valor_mao_obra,
                'valor_total': atendimento.valor_total,
                'observacoes': atendimento.observacoes,
                'status': atendimento.status.value
            },
            'cliente': {
                'nome': cliente.nome,
                'telefone': cliente.telefone,
                'email': cliente.email,
                'endereco': cliente.endereco,
                'veiculo_marca': cliente.veiculo_marca,
                'veiculo_modelo': cliente.veiculo_modelo,
                'veiculo_ano': cliente.veiculo_ano,
                'veiculo_placa': cliente.veiculo_placa,
                'veiculo_cor': cliente.veiculo_cor
            },
            'pecas': pecas_data
        }