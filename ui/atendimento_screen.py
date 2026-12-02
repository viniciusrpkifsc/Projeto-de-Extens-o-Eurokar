"""Tela de Atendimento/Novo Serviço"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime

from models.atendimento import Atendimento, StatusAtendimento
from models.peca import Peca
from services.atendimento_service import AtendimentoService
from services.estoque_service import EstoqueService
from ui.icons import get_icon_safe


class AtendimentoScreen(ttk.Frame):
    """Tela para novo atendimento ou lista de atendimentos"""

    def __init__(self, parent, atendimento_service: AtendimentoService,
                 estoque_service: EstoqueService, status_callback,
                 modo_lista=False, on_concluir=None, on_ver_recibo=None):
        super().__init__(parent)
        self.atendimento_service = atendimento_service
        self.estoque_service = estoque_service
        self.set_status = status_callback
        self.modo_lista = modo_lista
        self.on_concluir = on_concluir
        self.on_ver_recibo = on_ver_recibo
        self.atendimento_atual = None

        if modo_lista:
            self._criar_lista()
        else:
            self._criar_novo_atendimento()

    # === MODO LISTA ===

    def _criar_lista(self):
        """Cria interface para lista de atendimentos"""
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(toolbar, text="Atendimentos", style="Header.TLabel").pack(side=tk.LEFT)

        # Busca
        busca_frame = ttk.Frame(toolbar)
        busca_frame.pack(side=tk.LEFT, padx=20)

        ttk.Label(busca_frame, text="Buscar:").pack(side=tk.LEFT, padx=(0, 5))
        self.busca_var = tk.StringVar()
        self.busca_entry = ttk.Entry(busca_frame, textvariable=self.busca_var, width=30)
        self.busca_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.busca_entry.bind('<KeyRelease>', lambda e: self.carregar_lista())
        self.busca_entry.bind('<Return>', lambda e: self.carregar_lista())

        # Filtros
        filtro_frame = ttk.Frame(toolbar)
        filtro_frame.pack(side=tk.LEFT, padx=20)

        ttk.Label(filtro_frame, text="Status:").pack(side=tk.LEFT, padx=(0, 5))
        self.filtro_status = ttk.Combobox(filtro_frame, values=[s.value for s in StatusAtendimento] + ["TODOS"],
                                          state="readonly", width=15)
        self.filtro_status.set("TODOS")
        self.filtro_status.pack(side=tk.LEFT)
        self.filtro_status.bind('<<ComboboxSelected>>', lambda e: self.carregar_lista())

        # Botões com ícones
        btn_frame = ttk.Frame(toolbar)
        btn_frame.pack(side=tk.RIGHT)

        icon_novo = get_icon_safe('plus')
        icon_atualizar = get_icon_safe('export')

        btn_novo = ttk.Button(btn_frame, text=" Novo", image=icon_novo, compound=tk.LEFT, command=self._novo_atendimento, style="Primary.TButton")
        if icon_novo: btn_novo.image = icon_novo
        btn_novo.pack(side=tk.LEFT, padx=2)

        btn_atualizar = ttk.Button(btn_frame, text=" Atualizar", image=icon_atualizar, compound=tk.LEFT, command=self.carregar_lista)
        if icon_atualizar: btn_atualizar.image = icon_atualizar
        btn_atualizar.pack(side=tk.LEFT, padx=2)

        # Treeview
        tree_frame = ttk.Frame(self)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "data", "cliente", "veiculo", "status", "mao_obra", "total", "pecas")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("id", text="#")
        self.tree.heading("data", text="Data")
        self.tree.heading("cliente", text="Cliente")
        self.tree.heading("veiculo", text="Veículo")
        self.tree.heading("status", text="Status")
        self.tree.heading("mao_obra", text="Mão de Obra")
        self.tree.heading("total", text="Total")
        self.tree.heading("pecas", text="Peças")

        self.tree.column("id", width=50, anchor=tk.CENTER)
        self.tree.column("data", width=130, anchor=tk.CENTER)
        self.tree.column("cliente", width=180, anchor=tk.W)
        self.tree.column("veiculo", width=180, anchor=tk.W)
        self.tree.column("status", width=120, anchor=tk.CENTER)
        self.tree.column("mao_obra", width=100, anchor=tk.E)
        self.tree.column("total", width=100, anchor=tk.E)
        self.tree.column("pecas", width=60, anchor=tk.CENTER)

        vsb = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        # Tags para cores de status
        self.tree.tag_configure("ABERTO", background="#e3f2fd")
        self.tree.tag_configure("EM_ANDAMENTO", background="#fff3e0")
        self.tree.tag_configure("CONCLUIDO", background="#e8f5e9")
        self.tree.tag_configure("CANCELADO", background="#fce4ec")

        self.tree.bind('<Double-1>', lambda e: self._abrir_atendimento())

        # Botões de ação inferior com ícones
        action_frame = ttk.Frame(self)
        action_frame.pack(fill=tk.X, pady=(10, 0))

        icon_editar = get_icon_safe('clipboard')
        icon_recibo = get_icon_safe('file-pdf')
        icon_excluir = get_icon_safe('x-circle')

        btn_editar = ttk.Button(action_frame, text=" Editar", image=icon_editar, compound=tk.LEFT, command=self._abrir_atendimento)
        if icon_editar: btn_editar.image = icon_editar
        btn_editar.pack(side=tk.LEFT, padx=5)

        btn_recibo = ttk.Button(action_frame, text=" Recibo", image=icon_recibo, compound=tk.LEFT, command=self._ver_recibo)
        if icon_recibo: btn_recibo.image = icon_recibo
        btn_recibo.pack(side=tk.LEFT, padx=5)

        btn_excluir = ttk.Button(action_frame, text=" Excluir", image=icon_excluir, compound=tk.LEFT, command=self._excluir_atendimento)
        if icon_excluir: btn_excluir.image = icon_excluir
        btn_excluir.pack(side=tk.LEFT, padx=5)

        self.carregar_lista()

    def carregar_lista(self):
        """Carrega lista de atendimentos"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        status_filtro = self.filtro_status.get()
        status = None if status_filtro == "TODOS" else StatusAtendimento(status_filtro)

        busca = self.busca_var.get().strip()

        atendimentos = self.atendimento_service.listar_atendimentos(status=status, busca=busca)

        for at in atendimentos:
            cliente = self.atendimento_service.buscar_cliente_por_id(at.cliente_id)
            veiculo = f"{cliente.veiculo_marca or ''} {cliente.veiculo_modelo or ''}".strip()
            if cliente.veiculo_ano:
                veiculo += f" ({cliente.veiculo_ano})"

            qtd_pecas = len(at.pecas)

            self.tree.insert("", tk.END, values=(
                at.id,
                at.created_at.strftime("%d/%m/%Y %H:%M"),
                cliente.nome if cliente else "Desconhecido",
                veiculo or "-",
                at.status.value,
                f"R$ {at.valor_mao_obra:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                f"R$ {at.valor_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                qtd_pecas
            ), tags=(at.status.value,), iid=str(at.id))

    def _novo_atendimento(self):
        """Muda para modo novo atendimento"""
        self.modo_lista = False
        for widget in self.winfo_children():
            widget.destroy()
        self._criar_novo_atendimento()

    def _abrir_atendimento(self):
        """Abre atendimento selecionado para edição/visualização"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione um atendimento")
            return

        atendimento_id = int(selection[0])
        self.atendimento_atual = self.atendimento_service.buscar_atendimento_por_id(atendimento_id)
        if not self.atendimento_atual:
            messagebox.showerror("Erro", "Atendimento não encontrado")
            return

        # Muda para modo edição
        self.modo_lista = False
        for widget in self.winfo_children():
            widget.destroy()
        self._criar_edicao_atendimento()

    def _ver_recibo(self):
        """Abre recibo do atendimento selecionado"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione um atendimento")
            return

        atendimento_id = int(selection[0])
        if self.on_ver_recibo:
            self.on_ver_recibo(atendimento_id)

    def _excluir_atendimento(self):
        """Exclui atendimento selecionado"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione um atendimento")
            return

        atendimento_id = int(selection[0])
        at = self.atendimento_service.buscar_atendimento_por_id(atendimento_id)
        if not at:
            return

        if at.status == StatusAtendimento.CONCLUIDO:
            messagebox.showerror("Erro", "Não é possível excluir atendimento concluído")
            return

        if messagebox.askyesno("Confirmar", f"Excluir atendimento #{atendimento_id}?\nEsta ação não pode ser desfeita."):
            try:
                from database.db import get_session
                session = get_session()
                session.delete(at)
                session.commit()
                self.carregar_lista()
                messagebox.showinfo("Sucesso", "Atendimento excluído!")
            except Exception as e:
                messagebox.showerror("Erro", str(e))

    # === MODO NOVO/EDIÇÃO ===

    def _criar_novo_atendimento(self):
        """Cria interface para novo atendimento"""
        self.atendimento_atual = None
        self._criar_formulario_atendimento()
        self._novo_atendimento_interno()

    def _criar_edicao_atendimento(self):
        """Cria interface para edição de atendimento existente"""
        self._criar_formulario_atendimento()
        self._carregar_dados_atendimento()

    def _criar_formulario_atendimento(self):
        """Cria o formulário principal de atendimento"""
        # Toolbar
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        titulo = "Novo Atendimento" if not self.atendimento_atual else f"Atendimento #{self.atendimento_atual.id}"
        ttk.Label(toolbar, text=titulo, style="Header.TLabel").pack(side=tk.LEFT)

        # Status badge
        self.status_var = tk.StringVar()
        self.status_label = ttk.Label(toolbar, textvariable=self.status_var, font=("Segoe UI", 10, "bold"))
        self.status_label.pack(side=tk.RIGHT, padx=10)

        # Botões com ícones
        btn_frame = ttk.Frame(toolbar)
        btn_frame.pack(side=tk.RIGHT, padx=10)

        icon_recibo = get_icon_safe('file-pdf')
        icon_concluir = get_icon_safe('check-fat')
        icon_salvar = get_icon_safe('package')
        icon_voltar = get_icon_safe('box-arrow-up')

        # Recibo button for ABERTO and CONCLUIDO atendimentos
        if self.atendimento_atual and self.atendimento_atual.status in (StatusAtendimento.ABERTO, StatusAtendimento.CONCLUIDO):
            btn_recibo = ttk.Button(btn_frame, text=" Recibo", image=icon_recibo, compound=tk.LEFT, command=lambda: self.on_ver_recibo and self.on_ver_recibo(self.atendimento_atual.id))
            if icon_recibo: btn_recibo.image = icon_recibo
            btn_recibo.pack(side=tk.LEFT, padx=2)

        # Concluir button only for ABERTO
        if self.atendimento_atual and self.atendimento_atual.status == StatusAtendimento.ABERTO:
            btn_concluir = ttk.Button(btn_frame, text=" Concluir", image=icon_concluir, compound=tk.LEFT, command=self._concluir_atendimento, style="Primary.TButton")
            if icon_concluir: btn_concluir.image = icon_concluir
            btn_concluir.pack(side=tk.LEFT, padx=2)
            if icon_concluir: btn_concluir.image = icon_concluir
            btn_concluir.pack(side=tk.LEFT, padx=2)

        btn_salvar = ttk.Button(btn_frame, text=" Salvar", image=icon_salvar, compound=tk.LEFT, command=self._salvar_atendimento)
        if icon_salvar: btn_salvar.image = icon_salvar
        btn_salvar.pack(side=tk.LEFT, padx=2)

        btn_voltar = ttk.Button(btn_frame, text=" Voltar", image=icon_voltar, compound=tk.LEFT, command=self._voltar_lista)
        if icon_voltar: btn_voltar.image = icon_voltar
        btn_voltar.pack(side=tk.LEFT, padx=2)

        # Notebook para abas com ícones
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Ícones para abas
        icon_dados = get_icon_safe('clipboard')
        icon_pecas = get_icon_safe('toolbox')
        icon_valores = get_icon_safe('files')

        # Aba 1: Dados do Atendimento
        self.aba_dados = ttk.Frame(self.notebook, padding=15)
        tab_text_dados = " Dados do Atendimento"
        if icon_dados:
            self.notebook.add(self.aba_dados, text=tab_text_dados, image=icon_dados, compound=tk.LEFT)
        else:
            self.notebook.add(self.aba_dados, text=tab_text_dados)
        self._criar_aba_dados()

        # Aba 2: Peças
        self.aba_pecas = ttk.Frame(self.notebook, padding=15)
        tab_text_pecas = " Peças Utilizadas"
        if icon_pecas:
            self.notebook.add(self.aba_pecas, text=tab_text_pecas, image=icon_pecas, compound=tk.LEFT)
        else:
            self.notebook.add(self.aba_pecas, text=tab_text_pecas)
        self._criar_aba_pecas()

        # Aba 3: Valores (Resumo)
        self.aba_valores = ttk.Frame(self.notebook, padding=15)
        tab_text_valores = " Valores"
        if icon_valores:
            self.notebook.add(self.aba_valores, text=tab_text_valores, image=icon_valores, compound=tk.LEFT)
        else:
            self.notebook.add(self.aba_valores, text=tab_text_valores)
        self._criar_aba_valores()

        # Mantém referências
        self._tab_icons = [icon_dados, icon_pecas, icon_valores]

    def _criar_aba_dados(self):
        """Cria aba de dados do atendimento"""
        # Cliente
        cliente_frame = ttk.LabelFrame(self.aba_dados, text="Cliente", padding=10)
        cliente_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(cliente_frame, text="Cliente:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.cliente_var = tk.StringVar()
        self.cliente_combo = ttk.Combobox(cliente_frame, textvariable=self.cliente_var, width=50, state="readonly")
        self.cliente_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # Veículo (readonly, preenchido pelo cliente) - cria ANTES de carregar clientes
        ttk.Label(cliente_frame, text="Veículo:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.veiculo_var = tk.StringVar()
        ttk.Entry(cliente_frame, textvariable=self.veiculo_var, width=50, state="readonly").grid(row=1, column=1, sticky=tk.W, pady=5, padx=(10, 0), columnspan=2)

        self._carregar_clientes_combo()

        icon_novo_cliente = get_icon_safe('person-simple-walk')
        btn_novo_cliente = ttk.Button(cliente_frame, text=" Novo Cliente", image=icon_novo_cliente, compound=tk.LEFT, command=self._novo_cliente_popup)
        if icon_novo_cliente: btn_novo_cliente.image = icon_novo_cliente
        btn_novo_cliente.grid(row=0, column=2, padx=10)

        # Bind para atualizar veículo ao trocar cliente
        self.cliente_combo.bind('<<ComboboxSelected>>', self._atualizar_veiculo)

        # Descrição do serviço
        desc_frame = ttk.LabelFrame(self.aba_dados, text="Descrição do Serviço", padding=10)
        desc_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.desc_text = tk.Text(desc_frame, height=6, font=("Segoe UI", 10), wrap=tk.WORD)
        self.desc_text.pack(fill=tk.BOTH, expand=True)

        # Mão de obra
        mao_obra_frame = ttk.LabelFrame(self.aba_dados, text="Mão de Obra", padding=10)
        mao_obra_frame.pack(fill=tk.X)

        ttk.Label(mao_obra_frame, text="Valor (R$):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.mao_obra_var = tk.DoubleVar(value=0.0)
        ttk.Entry(mao_obra_frame, textvariable=self.mao_obra_var, width=20, font=("Segoe UI", 12)).grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        ttk.Button(mao_obra_frame, text="Atualizar Total", command=self._atualizar_totais).grid(row=0, column=2, padx=10)

        ttk.Label(mao_obra_frame, text="Observações:").grid(row=1, column=0, sticky=tk.NW, pady=5)
        self.obs_text = tk.Text(mao_obra_frame, height=3, font=("Segoe UI", 10), wrap=tk.WORD)
        self.obs_text.grid(row=1, column=1, columnspan=2, sticky="ew", pady=5, padx=(10, 0))

        mao_obra_frame.columnconfigure(1, weight=1)

    def _criar_aba_pecas(self):
        """Cria aba de peças do atendimento"""
        # Toolbar peças com ícones
        toolbar = ttk.Frame(self.aba_pecas)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(toolbar, text="Peças Utilizadas", style="Header.TLabel").pack(side=tk.LEFT)

        icon_add = get_icon_safe('plus')
        icon_edit = get_icon_safe('clipboard')
        icon_remove = get_icon_safe('x-circle')

        btn_add = ttk.Button(toolbar, text=" Adicionar Peça", image=icon_add, compound=tk.LEFT, command=self._adicionar_peca, style="Primary.TButton")
        if icon_add: btn_add.image = icon_add
        btn_add.pack(side=tk.RIGHT, padx=2)

        btn_edit = ttk.Button(toolbar, text=" Editar Qtd", image=icon_edit, compound=tk.LEFT, command=self._editar_quantidade_peca)
        if icon_edit: btn_edit.image = icon_edit
        btn_edit.pack(side=tk.RIGHT, padx=2)

        btn_remove = ttk.Button(toolbar, text=" Remover", image=icon_remove, compound=tk.LEFT, command=self._remover_peca)
        if icon_remove: btn_remove.image = icon_remove
        btn_remove.pack(side=tk.RIGHT, padx=2)

        # Treeview peças
        tree_frame = ttk.Frame(self.aba_pecas)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("codigo", "nome", "qtd", "preco", "subtotal")
        self.pecas_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")

        self.pecas_tree.heading("codigo", text="Código")
        self.pecas_tree.heading("nome", text="Nome")
        self.pecas_tree.heading("qtd", text="Qtd")
        self.pecas_tree.heading("preco", text="Preço Unit.")
        self.pecas_tree.heading("subtotal", text="Subtotal")

        self.pecas_tree.column("codigo", width=100, anchor=tk.CENTER)
        self.pecas_tree.column("nome", width=250, anchor=tk.W)
        self.pecas_tree.column("qtd", width=60, anchor=tk.CENTER)
        self.pecas_tree.column("preco", width=100, anchor=tk.E)
        self.pecas_tree.column("subtotal", width=100, anchor=tk.E)

        vsb = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.pecas_tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.pecas_tree.xview)
        self.pecas_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.pecas_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        self.pecas_tree.bind('<Double-1>', lambda e: self._editar_quantidade_peca())

    def _criar_aba_valores(self):
        """Cria aba de resumo de valores"""
        # Card de resumo
        resumo_frame = ttk.LabelFrame(self.aba_valores, text="Resumo Financeiro", padding=20)
        resumo_frame.pack(fill=tk.X, pady=(0, 20))

        # Grid de valores
        self.valor_mao_obra_label = ttk.Label(resumo_frame, text="R$ 0,00", font=("Segoe UI", 14, "bold"), foreground="#2c3e50")
        self.valor_pecas_label = ttk.Label(resumo_frame, text="R$ 0,00", font=("Segoe UI", 14, "bold"), foreground="#27ae60")
        self.valor_total_label = ttk.Label(resumo_frame, text="R$ 0,00", font=("Segoe UI", 20, "bold"), foreground="#e74c3c")

        ttk.Label(resumo_frame, text="Mão de Obra:", font=("Segoe UI", 11)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.valor_mao_obra_label.grid(row=0, column=1, sticky=tk.E, pady=5, padx=20)

        ttk.Label(resumo_frame, text="Peças:", font=("Segoe UI", 11)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.valor_pecas_label.grid(row=1, column=1, sticky=tk.E, pady=5, padx=20)

        ttk.Separator(resumo_frame, orient=tk.HORIZONTAL).grid(row=2, column=0, columnspan=2, sticky="ew", pady=10)

        ttk.Label(resumo_frame, text="TOTAL:", font=("Segoe UI", 12, "bold")).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.valor_total_label.grid(row=3, column=1, sticky=tk.E, pady=5, padx=20)

        resumo_frame.columnconfigure(1, weight=1)

        # Detalhamento das peças
        det_frame = ttk.LabelFrame(self.aba_valores, text="Detalhamento das Peças", padding=10)
        det_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("item", "codigo", "nome", "qtd", "preco", "subtotal")
        self.det_tree = ttk.Treeview(det_frame, columns=columns, show="headings", height=8)

        self.det_tree.heading("item", text="#")
        self.det_tree.heading("codigo", text="Código")
        self.det_tree.heading("nome", text="Nome")
        self.det_tree.heading("qtd", text="Qtd")
        self.det_tree.heading("preco", text="Preço Unit.")
        self.det_tree.heading("subtotal", text="Subtotal")

        self.det_tree.column("item", width=40, anchor=tk.CENTER)
        self.det_tree.column("codigo", width=100, anchor=tk.CENTER)
        self.det_tree.column("nome", width=200, anchor=tk.W)
        self.det_tree.column("qtd", width=60, anchor=tk.CENTER)
        self.det_tree.column("preco", width=100, anchor=tk.E)
        self.det_tree.column("subtotal", width=100, anchor=tk.E)

        vsb = ttk.Scrollbar(det_frame, orient=tk.VERTICAL, command=self.det_tree.yview)
        self.det_tree.configure(yscrollcommand=vsb.set)
        self.det_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

    def _carregar_clientes_combo(self):
        """Carrega clientes no combobox"""
        clientes = self.atendimento_service.listar_clientes()
        self.clientes_map = {}
        valores = []
        for c in clientes:
            display = f"{c.nome}"
            if c.veiculo_placa:
                display += f" - {c.veiculo_placa}"
            self.clientes_map[display] = c.id
            valores.append(display)
        self.cliente_combo['values'] = valores
        # Seleciona o primeiro cliente por padrão se houver clientes
        if valores:
            self.cliente_var.set(valores[0])
            self._atualizar_veiculo()

    def _atualizar_veiculo(self, event=None):
        """Atualiza campo de veículo baseado no cliente selecionado"""
        display = self.cliente_var.get()
        if display in self.clientes_map:
            cliente_id = self.clientes_map[display]
            cliente = self.atendimento_service.buscar_cliente_por_id(cliente_id)
            if cliente:
                veiculo = f"{cliente.veiculo_marca or ''} {cliente.veiculo_modelo or ''}".strip()
                if cliente.veiculo_ano:
                    veiculo += f" ({cliente.veiculo_ano})"
                if cliente.veiculo_cor:
                    veiculo += f" - {cliente.veiculo_cor}"
                if cliente.veiculo_placa:
                    veiculo += f" - {cliente.veiculo_placa}"
                self.veiculo_var.set(veiculo or "Não informado")

    def _novo_cliente_popup(self):
        """Abre popup para novo cliente"""
        from ui.cliente_screen import ClienteDialog
        dialog = ClienteDialog(self, "Novo Cliente")
        self.wait_window(dialog)
        if dialog.resultado:
            try:
                cliente = self.atendimento_service.criar_cliente(**dialog.resultado)
                self._carregar_clientes_combo()
                self.cliente_var.set(f"{cliente.nome} - {cliente.veiculo_placa}" if cliente.veiculo_placa else cliente.nome)
                self._atualizar_veiculo()
            except Exception as e:
                messagebox.showerror("Erro", str(e))

    def _novo_atendimento_interno(self):
        """Inicializa novo atendimento (sem salvar no banco ainda)"""
        # Não cria no banco ainda - só inicializa o formulário vazio
        self.atendimento_atual = None
        self._atualizar_totais()
        self._atualizar_status_badge()

    def _carregar_dados_atendimento(self):
        """Carrega dados do atendimento para edição"""
        if not self.atendimento_atual:
            return

        at = self.atendimento_atual
        cliente = self.atendimento_service.buscar_cliente_por_id(at.cliente_id)

        # Cliente - busca flexível no combobox
        if cliente:
            display = f"{cliente.nome}"
            if cliente.veiculo_placa:
                display += f" - {cliente.veiculo_placa}"

            # Garante que o combobox está populado
            if not self.clientes_map:
                self._carregar_clientes_combo()

            # Busca flexível - ignora diferenças de espaços
            cliente_encontrado = False
            for key in self.clientes_map:
                if key.strip() == display.strip():
                    self.cliente_var.set(key)
                    cliente_encontrado = True
                    break

            if not cliente_encontrado:
                # Fallback: tenta seleção exata
                if display in self.clientes_map:
                    self.cliente_var.set(display)
                    cliente_encontrado = True

            if cliente_encontrado:
                self._atualizar_veiculo()
            else:
                print(f"DEBUG: Cliente não encontrado no combo. display='{display}', disponíveis={list(self.clientes_map.keys())}")

        # Descrição
        self.desc_text.delete("1.0", tk.END)
        self.desc_text.insert("1.0", at.descricao or "")

        # Mão de obra
        self.mao_obra_var.set(at.valor_mao_obra)

        # Observações
        self.obs_text.delete("1.0", tk.END)
        self.obs_text.insert("1.0", at.observacoes or "")

        # Peças
        self._carregar_pecas_tree()

        # Totais
        self._atualizar_totais()
        self._atualizar_status_badge()

    def _atualizar_status_badge(self):
        """Atualiza badge de status"""
        if self.atendimento_atual:
            status = self.atendimento_atual.status.value
            cores = {
                "ABERTO": "#2196f3",
                "EM_ANDAMENTO": "#ff9800",
                "CONCLUIDO": "#4caf50",
                "CANCELADO": "#f44336"
            }
            icons_status = {
                "ABERTO": get_icon_safe('files'),
                "EM_ANDAMENTO": get_icon_safe('person-simple-walk'),
                "CONCLUIDO": get_icon_safe('check-fat'),
                "CANCELADO": get_icon_safe('x-circle')
            }
            icon = icons_status.get(status)
            if icon:
                self.status_var.set(f"  {status}")
                self.status_label.config(image=icon, compound=tk.LEFT, foreground=cores.get(status, "#333"))
                self.status_label.image = icon
            else:
                self.status_var.set(f"Status: {status}")
                self.status_label.config(foreground=cores.get(status, "#333"))
        else:
            icon_novo = get_icon_safe('files')
            if icon_novo:
                self.status_var.set("  NOVO")
                self.status_label.config(image=icon_novo, compound=tk.LEFT, foreground="#2196f3")
                self.status_label.image = icon_novo
            else:
                self.status_var.set("Status: NOVO")
                self.status_label.config(foreground="#2196f3")

    def _carregar_pecas_tree(self):
        """Carrega peças do atendimento na treeview"""
        for item in self.pecas_tree.get_children():
            self.pecas_tree.delete(item)

        for item in self.det_tree.get_children():
            self.det_tree.delete(item)

        if not self.atendimento_atual:
            return

        for i, ap in enumerate(self.atendimento_atual.pecas, 1):
            self.pecas_tree.insert("", tk.END, values=(
                ap.peca.codigo,
                ap.peca.nome,
                ap.quantidade,
                f"R$ {ap.preco_unitario_momento:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                f"R$ {ap.subtotal:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            ), iid=str(ap.id))

            self.det_tree.insert("", tk.END, values=(
                i,
                ap.peca.codigo,
                ap.peca.nome,
                ap.quantidade,
                f"R$ {ap.preco_unitario_momento:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                f"R$ {ap.subtotal:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            ))

    def _adicionar_peca(self):
        """Adiciona peça ao atendimento"""
        if not self.atendimento_atual:
            # Precisa salvar primeiro para ter ID
            if not self._salvar_atendimento(silent=True):
                return

        # Seleção de peça
        dialog = SelecaoPecaDialog(self, self.estoque_service)
        self.wait_window(dialog)
        if dialog.peca_selecionada and dialog.quantidade:
            try:
                self.atendimento_service.adicionar_peca(
                    self.atendimento_atual.id,
                    dialog.peca_selecionada.id,
                    dialog.quantidade
                )
                self.atendimento_atual = self.atendimento_service.buscar_atendimento_por_id(self.atendimento_atual.id)
                self._carregar_pecas_tree()
                self._atualizar_totais()
                messagebox.showinfo("Sucesso", "Peça adicionada!")
            except ValueError as e:
                messagebox.showerror("Erro", str(e))

    def _editar_quantidade_peca(self):
        """Edita quantidade de peça no atendimento (operação atômica)"""
        selection = self.pecas_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma peça")
            return

        ap_id = int(selection[0])
        ap = None
        for item in self.atendimento_atual.pecas:
            if item.id == ap_id:
                ap = item
                break

        if not ap:
            return

        nova_qtd = simpledialog.askinteger("Editar Quantidade",
                                          f"Peça: {ap.peca.nome}\nQuantidade atual: {ap.quantidade}\nEstoque disponível: {ap.peca.quantidade_estoque + ap.quantidade}\n\nNova quantidade:",
                                          minvalue=1, maxvalue=ap.peca.quantidade_estoque + ap.quantidade,
                                          parent=self)
        if nova_qtd and nova_qtd != ap.quantidade:
            try:
                # Atualização atômica - única transação
                self.atendimento_service.atualizar_quantidade_peca(
                    self.atendimento_atual.id, ap.peca_id, nova_qtd)
                self.atendimento_atual = self.atendimento_service.buscar_atendimento_por_id(self.atendimento_atual.id)
                self._carregar_pecas_tree()
                self._atualizar_totais()
                messagebox.showinfo("Sucesso", "Quantidade atualizada!")
            except ValueError as e:
                messagebox.showerror("Erro", str(e))

    def _remover_peca(self):
        """Remove peça do atendimento"""
        selection = self.pecas_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma peça")
            return

        ap_id = int(selection[0])
        ap = None
        for item in self.atendimento_atual.pecas:
            if item.id == ap_id:
                ap = item
                break

        if not ap:
            return

        if messagebox.askyesno("Confirmar", f"Remover '{ap.peca.nome}' do atendimento?"):
            try:
                self.atendimento_service.remover_peca(self.atendimento_atual.id, ap.peca_id)
                self.atendimento_atual = self.atendimento_service.buscar_atendimento_por_id(self.atendimento_atual.id)
                self._carregar_pecas_tree()
                self._atualizar_totais()
                messagebox.showinfo("Sucesso", "Peça removida!")
            except ValueError as e:
                messagebox.showerror("Erro", str(e))

    def _atualizar_totais(self):
        """Atualiza labels de totais"""
        if not self.atendimento_atual:
            # Calcula baseado no formulário
            mao_obra = self.mao_obra_var.get()
            total_pecas = sum(float(self.pecas_tree.item(item)['values'][4].replace("R$ ", "").replace(".", "").replace(",", "."))
                              for item in self.pecas_tree.get_children()) if self.pecas_tree.get_children() else 0
            total = mao_obra + total_pecas
        else:
            mao_obra = self.atendimento_atual.valor_mao_obra
            total_pecas = sum(ap.subtotal for ap in self.atendimento_atual.pecas)
            total = self.atendimento_atual.valor_total

        self.valor_mao_obra_label.config(text=f"R$ {mao_obra:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        self.valor_pecas_label.config(text=f"R$ {total_pecas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        self.valor_total_label.config(text=f"R$ {total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

    def _salvar_atendimento(self, silent=False):
        """Salva o atendimento"""
        # Garante que o combobox está populado
        if not self.clientes_map:
            self._carregar_clientes_combo()

        # Valida cliente - mais robusto
        display = self.cliente_var.get().strip() if self.cliente_var.get() else ""

        # Tenta encontrar o cliente no mapa (com ou sem espaços extras)
        cliente_id = None
        if display:
            # Busca exata
            if display in self.clientes_map:
                cliente_id = self.clientes_map[display]
            else:
                # Busca flexível - ignora diferenças de espaços
                for key, value in self.clientes_map.items():
                    if key.strip() == display:
                        cliente_id = value
                        break

        if not cliente_id:
            if not silent:
                # Debug info
                print(f"DEBUG: display='{display}', clientes_map keys={list(self.clientes_map.keys())}")
                messagebox.showerror("Erro", "Selecione um cliente válido na lista")
            return False
        descricao = self.desc_text.get("1.0", tk.END).strip()
        mao_obra = self.mao_obra_var.get()
        observacoes = self.obs_text.get("1.0", tk.END).strip()

        if self.atendimento_atual:
            # Atualiza existente
            self.atendimento_atual.cliente_id = cliente_id
            self.atendimento_atual.descricao = descricao
            self.atendimento_atual.valor_mao_obra = mao_obra
            self.atendimento_atual.observacoes = observacoes
            self.atendimento_service._recalcular_total(self.atendimento_atual.id)
            from database.db import get_session
            session = get_session()
            session.commit()
            self.atendimento_atual = self.atendimento_service.buscar_atendimento_por_id(self.atendimento_atual.id)
        else:
            # Cria novo
            self.atendimento_atual = self.atendimento_service.criar_atendimento(
                cliente_id=cliente_id,
                descricao=descricao,
                valor_mao_obra=mao_obra
            )
            self.atendimento_atual.observacoes = observacoes
            from database.db import get_session
            session = get_session()
            session.commit()

        self._atualizar_totais()
        self._atualizar_status_badge()

        if not silent:
            messagebox.showinfo("Sucesso", f"Atendimento #{self.atendimento_atual.id} salvo com sucesso!")
            self.set_status(f"Atendimento #{self.atendimento_atual.id} salvo")

        return True

    def _concluir_atendimento(self):
        """Conclui o atendimento"""
        if not self.atendimento_atual:
            messagebox.showwarning("Aviso", "Salve o atendimento primeiro")
            return

        if not self._salvar_atendimento(silent=True):
            return

        observacoes = self.obs_text.get("1.0", tk.END).strip()

        if messagebox.askyesno("Confirmar", f"Concluir atendimento #{self.atendimento_atual.id}?\nIsso dará baixa no estoque das peças."):
            try:
                self.atendimento_service.concluir_atendimento(self.atendimento_atual.id, observacoes)
                self.atendimento_atual = self.atendimento_service.buscar_atendimento_por_id(self.atendimento_atual.id)
                self._carregar_pecas_tree()
                self._atualizar_totais()
                self._atualizar_status_badge()
                messagebox.showinfo("Sucesso", "Atendimento concluído! Estoque atualizado.")
                self.set_status(f"Atendimento #{self.atendimento_atual.id} concluído")

                if self.on_concluir:
                    self.on_concluir(self.atendimento_atual.id)
            except ValueError as e:
                messagebox.showerror("Erro", str(e))

    def _voltar_lista(self):
        """Volta para lista de atendimentos"""
        self.modo_lista = True
        for widget in self.winfo_children():
            widget.destroy()
        self._criar_lista()


class SelecaoPecaDialog(tk.Toplevel):
    """Diálogo para seleção de peça"""

    def __init__(self, parent, estoque_service):
        super().__init__(parent)
        self.title("Selecionar Peça")
        self.geometry("600x450")
        self.transient(parent)
        self.grab_set()

        self.estoque_service = estoque_service
        self.peca_selecionada = None
        self.quantidade = None

        self._criar_interface()
        self._centralizar()

    def _criar_interface(self):
        main = ttk.Frame(self, padding=15)
        main.pack(fill=tk.BOTH, expand=True)

        # Busca
        busca_frame = ttk.Frame(main)
        busca_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(busca_frame, text="Buscar:").pack(side=tk.LEFT, padx=(0, 5))
        self.busca_var = tk.StringVar()
        busca_entry = ttk.Entry(busca_frame, textvariable=self.busca_var, width=30)
        busca_entry.pack(side=tk.LEFT, padx=(0, 10))
        busca_entry.bind('<KeyRelease>', lambda e: self._filtrar_lista())

        # Treeview
        tree_frame = ttk.Frame(main)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("codigo", "nome", "estoque", "minimo", "preco")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("codigo", text="Código")
        self.tree.heading("nome", text="Nome")
        self.tree.heading("estoque", text="Estoque")
        self.tree.heading("minimo", text="Mín.")
        self.tree.heading("preco", text="Preço Unit.")

        self.tree.column("codigo", width=100, anchor=tk.CENTER)
        self.tree.column("nome", width=250, anchor=tk.W)
        self.tree.column("estoque", width=80, anchor=tk.CENTER)
        self.tree.column("minimo", width=60, anchor=tk.CENTER)
        self.tree.column("preco", width=100, anchor=tk.E)

        vsb = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        self.tree.tag_configure("baixo", background="#fdeaea")
        self.tree.bind('<Double-1>', lambda e: self._confirmar())

        # Quantidade
        qtd_frame = ttk.Frame(main)
        qtd_frame.pack(fill=tk.X, pady=10)

        ttk.Label(qtd_frame, text="Quantidade:").pack(side=tk.LEFT, padx=(0, 10))
        self.qtd_var = tk.IntVar(value=1)
        ttk.Spinbox(qtd_frame, from_=1, to=999, textvariable=self.qtd_var, width=10).pack(side=tk.LEFT)

        # Botões com ícones
        btn_frame = ttk.Frame(main)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        icon_cancelar = get_icon_safe('x-circle')
        icon_adicionar = get_icon_safe('plus')

        btn_cancelar = ttk.Button(btn_frame, text=" Cancelar", image=icon_cancelar, compound=tk.LEFT, command=self.destroy)
        if icon_cancelar: btn_cancelar.image = icon_cancelar
        btn_cancelar.pack(side=tk.RIGHT, padx=5)

        btn_adicionar = ttk.Button(btn_frame, text=" Adicionar", image=icon_adicionar, compound=tk.LEFT, command=self._confirmar, style="Primary.TButton")
        if icon_adicionar: btn_adicionar.image = icon_adicionar
        btn_adicionar.pack(side=tk.RIGHT, padx=5)

        self._carregar_pecas()

    def _carregar_pecas(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        pecas = self.estoque_service.listar_todas()
        for peca in pecas:
            tag = "baixo" if peca.estoque_baixo else ""
            self.tree.insert("", tk.END, values=(
                peca.codigo,
                peca.nome,
                peca.quantidade_estoque,
                peca.quantidade_minima,
                f"R$ {peca.preco_unitario:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            ), tags=(tag,), iid=str(peca.id))

    def _filtrar_lista(self):
        busca = self.busca_var.get().strip().lower()
        for item in self.tree.get_children():
            self.tree.delete(item)

        pecas = self.estoque_service.listar_todas(busca=busca)
        for peca in pecas:
            tag = "baixo" if peca.estoque_baixo else ""
            self.tree.insert("", tk.END, values=(
                peca.codigo,
                peca.nome,
                peca.quantidade_estoque,
                peca.quantidade_minima,
                f"R$ {peca.preco_unitario:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            ), tags=(tag,), iid=str(peca.id))

    def _confirmar(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma peça")
            return

        peca_id = int(selection[0])
        peca = self.estoque_service.buscar_por_id(peca_id)

        if peca.quantidade_estoque == 0:
            if not messagebox.askyesno("Estoque Zero", f"Peça '{peca.nome}' tem estoque zero. Deseja continuar mesmo assim?"):
                return

        self.peca_selecionada = peca
        self.quantidade = self.qtd_var.get()
        self.destroy()

    def _centralizar(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width() // 2) - (self.winfo_width() // 2)
        y = self.master.winfo_y() + (self.master.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")