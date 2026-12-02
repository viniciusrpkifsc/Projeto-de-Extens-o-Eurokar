"""Tela de Estoque de Peças"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from models.peca import Peca
from services.estoque_service import EstoqueService
from ui.icons import get_icon_safe


class EstoqueScreen(ttk.Frame):
    """Tela para gestão de estoque de peças"""

    def __init__(self, parent, estoque_service: EstoqueService, status_callback):
        super().__init__(parent)
        self.estoque_service = estoque_service
        self.set_status = status_callback
        self._criar_interface()
        self.carregar_lista()

    def _criar_interface(self):
        """Cria a interface da tela de estoque"""
        # Toolbar
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(toolbar, text="Estoque de Peças", style="Header.TLabel").pack(side=tk.LEFT)

        # Busca
        busca_frame = ttk.Frame(toolbar)
        busca_frame.pack(side=tk.RIGHT)

        ttk.Label(busca_frame, text="Buscar:").pack(side=tk.LEFT, padx=(0, 5))
        self.busca_var = tk.StringVar()
        self.busca_entry = ttk.Entry(busca_frame, textvariable=self.busca_var, width=25)
        self.busca_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.busca_entry.bind('<KeyRelease>', lambda e: self.carregar_lista())
        self.busca_entry.bind('<Return>', lambda e: self.carregar_lista())

        self.apenas_baixo_var = tk.BooleanVar()
        ttk.Checkbutton(busca_frame, text="Apenas estoque baixo",
                       variable=self.apenas_baixo_var,
                       command=self.carregar_lista).pack(side=tk.LEFT, padx=(10, 0))

        # Botões de ação com ícones
        botoes_frame = ttk.Frame(toolbar)
        botoes_frame.pack(side=tk.RIGHT, padx=10)

        botoes = [
            (" Nova Peça", "plus", self.nova_peca, "Primary.TButton"),
            (" Entrada", "box-arrow-down", self.entrada_estoque, None),
            (" Saída", "box-arrow-up", self.saida_estoque, None),
            (" Histórico", "clipboard", self.ver_historico, None),
            (" Mais Usadas", "files", self.ver_mais_usadas, None),
        ]

        for texto, icon_name, comando, style in botoes:
            icon = get_icon_safe(icon_name)
            btn = ttk.Button(botoes_frame, text=texto, image=icon, compound=tk.LEFT, command=comando, style=style or "TButton")
            if icon:
                btn.image = icon
            btn.pack(side=tk.LEFT, padx=2)

        # Treeview
        tree_frame = ttk.Frame(self)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("codigo", "nome", "estoque", "minimo", "preco", "unidade", "status")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="extended")

        self.tree.heading("codigo", text="Código")
        self.tree.heading("nome", text="Nome")
        self.tree.heading("estoque", text="Estoque")
        self.tree.heading("minimo", text="Mín.")
        self.tree.heading("preco", text="Preço Unit.")
        self.tree.heading("unidade", text="Un.")
        self.tree.heading("status", text="Status")

        self.tree.column("codigo", width=100, anchor=tk.CENTER)
        self.tree.column("nome", width=250, anchor=tk.W)
        self.tree.column("estoque", width=80, anchor=tk.CENTER)
        self.tree.column("minimo", width=60, anchor=tk.CENTER)
        self.tree.column("preco", width=100, anchor=tk.E)
        self.tree.column("unidade", width=60, anchor=tk.CENTER)
        self.tree.column("status", width=120, anchor=tk.CENTER)

        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        # Tags para cores
        self.tree.tag_configure("baixo", background="#fdeaea")
        self.tree.tag_configure("critico", background="#fab0b0")
        self.tree.tag_configure("ok", background="#e8f8e8")

        # Menu de contexto
        self._criar_menu_contexto()

        # Bind duplo clique
        self.tree.bind('<Double-1>', lambda e: self.editar_peca())

        # Barra de info inferior
        info_frame = ttk.Frame(self)
        info_frame.pack(fill=tk.X, pady=(10, 0))

        self.info_label = ttk.Label(info_frame, text="", font=("Segoe UI", 9), foreground="#666")
        self.info_label.pack(side=tk.LEFT)

    def _criar_menu_contexto(self):
        """Cria menu de contexto (botão direito)"""
        self.context_menu = tk.Menu(self, tearoff=0)

        # Carrega ícones para o menu
        self._ctx_icons = {
            'editar': get_icon_safe('clipboard'),
            'entrada': get_icon_safe('box-arrow-down'),
            'saida': get_icon_safe('box-arrow-up'),
            'ajustar': get_icon_safe('scales'),
            'historico': get_icon_safe('clipboard'),
            'excluir': get_icon_safe('x-circle'),
        }

        self.context_menu.add_command(label=" Editar", image=self._ctx_icons.get('editar'), compound=tk.LEFT, command=self.editar_peca)
        self.context_menu.add_command(label=" Entrada", image=self._ctx_icons.get('entrada'), compound=tk.LEFT, command=self.entrada_estoque)
        self.context_menu.add_command(label=" Saída", image=self._ctx_icons.get('saida'), compound=tk.LEFT, command=self.saida_estoque)
        self.context_menu.add_command(label=" Ajustar", image=self._ctx_icons.get('ajustar'), compound=tk.LEFT, command=self.ajustar_estoque)
        self.context_menu.add_separator()
        self.context_menu.add_command(label=" Histórico", image=self._ctx_icons.get('historico'), compound=tk.LEFT, command=self.ver_historico)
        self.context_menu.add_separator()
        self.context_menu.add_command(label=" Excluir", image=self._ctx_icons.get('excluir'), compound=tk.LEFT, command=self.excluir_peca)

        self.tree.bind('<Button-3>', self._mostrar_menu_contexto)

    def _mostrar_menu_contexto(self, event):
        """Mostra menu de contexto"""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.tk_popup(event.x_root, event.y_root)

    def carregar_lista(self):
        """Carrega a lista de peças na treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        busca = self.busca_var.get().strip()
        apenas_baixo = self.apenas_baixo_var.get()

        pecas = self.estoque_service.listar_todas(apenas_baixo=apenas_baixo, busca=busca)

        count_baixo = 0
        for peca in pecas:
            if peca.estoque_baixo:
                count_baixo += 1
                if peca.quantidade_estoque == 0:
                    tag = "critico"
                    status = " ZERADO"
                else:
                    tag = "baixo"
                    status = " BAIXO"
            else:
                tag = "ok"
                status = " OK"

            self.tree.insert("", tk.END, values=(
                peca.codigo,
                peca.nome,
                peca.quantidade_estoque,
                peca.quantidade_minima,
                f"R$ {peca.preco_unitario:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                peca.unidade,
                status
            ), tags=(tag,), iid=str(peca.id))

        total = len(pecas)
        self.info_label.config(text=f"Total: {total} peça(s) | Estoque baixo: {count_baixo}")

    def _get_peca_selecionada(self) -> Peca:
        """Retorna a peça selecionada ou None"""
        selection = self.tree.selection()
        if not selection:
            return None
        peca_id = int(selection[0])
        return self.estoque_service.buscar_por_id(peca_id)

    # === Ações ===

    def nova_peca(self):
        """Abre diálogo para nova peça"""
        dialog = PecaDialog(self, "Nova Peça")
        self.wait_window(dialog)
        if dialog.resultado:
            try:
                self.estoque_service.criar(**dialog.resultado)
                self.carregar_lista()
                self.set_status("Peça cadastrada com sucesso")
                messagebox.showinfo("Sucesso", "Peça cadastrada com sucesso!")
            except ValueError as e:
                messagebox.showerror("Erro", str(e))

    def editar_peca(self):
        """Edita a peça selecionada"""
        peca = self._get_peca_selecionada()
        if not peca:
            messagebox.showwarning("Aviso", "Selecione uma peça para editar")
            return

        dialog = PecaDialog(self, "Editar Peça", peca)
        self.wait_window(dialog)
        if dialog.resultado:
            try:
                self.estoque_service.atualizar(peca.id, **dialog.resultado)
                self.carregar_lista()
                self.set_status("Peça atualizada com sucesso")
                messagebox.showinfo("Sucesso", "Peça atualizada com sucesso!")
            except ValueError as e:
                messagebox.showerror("Erro", str(e))

    def entrada_estoque(self):
        """Registra entrada no estoque"""
        peca = self._get_peca_selecionada()
        if not peca:
            messagebox.showwarning("Aviso", "Selecione uma peça")
            return

        qtd = simpledialog.askinteger("Entrada no Estoque",
                                      f"Peça: {peca.nome}\nEstoque atual: {peca.quantidade_estoque}\n\nQuantidade a entrar:",
                                      minvalue=1, parent=self)
        if qtd:
            motivo = simpledialog.askstring("Motivo", "Motivo da entrada (opcional):",
                                           initialvalue="Compra/Reposição", parent=self) or "Entrada manual"
            try:
                self.estoque_service.entrada(peca.id, qtd, motivo)
                self.carregar_lista()
                self.set_status(f"Entrada de {qtd} unidade(s) registrada")
                messagebox.showinfo("Sucesso", f"Entrada de {qtd} unidade(s) registrada!")
            except ValueError as e:
                messagebox.showerror("Erro", str(e))

    def saida_estoque(self):
        """Registra saída do estoque"""
        peca = self._get_peca_selecionada()
        if not peca:
            messagebox.showwarning("Aviso", "Selecione uma peça")
            return

        qtd = simpledialog.askinteger("Saída do Estoque",
                                      f"Peça: {peca.nome}\nEstoque atual: {peca.quantidade_estoque}\n\nQuantidade a sair:",
                                      minvalue=1, maxvalue=peca.quantidade_estoque, parent=self)
        if qtd:
            motivo = simpledialog.askstring("Motivo", "Motivo da saída (opcional):",
                                           initialvalue="Uso interno/Venda", parent=self) or "Saída manual"
            try:
                self.estoque_service.saida(peca.id, qtd, motivo)
                self.carregar_lista()
                self.set_status(f"Saída de {qtd} unidade(s) registrada")
                messagebox.showinfo("Sucesso", f"Saída de {qtd} unidade(s) registrada!")
            except ValueError as e:
                messagebox.showerror("Erro", str(e))

    def ajustar_estoque(self):
        """Ajusta estoque para valor específico"""
        peca = self._get_peca_selecionada()
        if not peca:
            messagebox.showwarning("Aviso", "Selecione uma peça")
            return

        nova_qtd = simpledialog.askinteger("Ajuste de Estoque",
                                          f"Peça: {peca.nome}\nEstoque atual: {peca.quantidade_estoque}\n\nNova quantidade:",
                                          minvalue=0, parent=self)
        if nova_qtd is not None:
            motivo = simpledialog.askstring("Motivo", "Motivo do ajuste (opcional):",
                                           initialvalue="Ajuste manual/Inventário", parent=self) or "Ajuste manual"
            try:
                self.estoque_service.ajustar(peca.id, nova_qtd, motivo)
                self.carregar_lista()
                self.set_status(f"Estoque ajustado para {nova_qtd}")
                messagebox.showinfo("Sucesso", f"Estoque ajustado para {nova_qtd}!")
            except ValueError as e:
                messagebox.showerror("Erro", str(e))

    def ver_historico(self):
        """Mostra histórico de movimentações da peça"""
        peca = self._get_peca_selecionada()
        if not peca:
            messagebox.showwarning("Aviso", "Selecione uma peça")
            return

        historico = self.estoque_service.get_historico(peca.id)
        HistoricoDialog(self, peca, historico)

    def ver_mais_usadas(self):
        """Mostra relatório de peças mais usadas"""
        mais_usadas = self.estoque_service.get_pecas_mais_usadas(15)
        MaisUsadasDialog(self, mais_usadas)

    def excluir_peca(self):
        """Exclui a peça selecionada"""
        peca = self._get_peca_selecionada()
        if not peca:
            messagebox.showwarning("Aviso", "Selecione uma peça")
            return

        if messagebox.askyesno("Confirmar", f"Excluir peça '{peca.nome}'?\nEsta ação não pode ser desfeita."):
            try:
                self.estoque_service.excluir(peca.id)
                self.carregar_lista()
                self.set_status("Peça excluída")
                messagebox.showinfo("Sucesso", "Peça excluída com sucesso!")
            except ValueError as e:
                messagebox.showerror("Erro", str(e))


class PecaDialog(tk.Toplevel):
    """Diálogo para cadastro/edição de peça"""

    def __init__(self, parent, titulo, peca=None):
        super().__init__(parent)
        self.title(titulo)
        self.geometry("450x500")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.peca = peca
        self.resultado = None

        self._criar_campos()
        self._centralizar()

    def _criar_campos(self):
        main = ttk.Frame(self, padding=20)
        main.pack(fill=tk.BOTH, expand=True)

        # Campos
        campos = [
            ("Código*", "codigo", ""),
            ("Nome*", "nome", ""),
            ("Descrição", "descricao", ""),
            ("Quantidade Inicial", "quantidade_estoque", 0),
            ("Quantidade Mínima", "quantidade_minima", 5),
            ("Preço Unitário", "preco_unitario", 0.0),
            ("Unidade", "unidade", "UN"),
        ]

        self.vars = {}

        for i, (label, key, default) in enumerate(campos):
            ttk.Label(main, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)

            if key in ("quantidade_estoque", "quantidade_minima"):
                var = tk.IntVar(value=getattr(self.peca, key, default) if self.peca else default)
                ttk.Spinbox(main, from_=0, to=999999, textvariable=var, width=25).grid(row=i, column=1, pady=5, sticky=tk.W)
            elif key == "preco_unitario":
                var = tk.DoubleVar(value=getattr(self.peca, key, default) if self.peca else default)
                ttk.Entry(main, textvariable=var, width=28).grid(row=i, column=1, pady=5, sticky=tk.W)
            else:
                var = tk.StringVar(value=getattr(self.peca, key, default) if self.peca else default)
                ttk.Entry(main, textvariable=var, width=28).grid(row=i, column=1, pady=5, sticky=tk.W)

            self.vars[key] = var

        # Botões
        btn_frame = ttk.Frame(main)
        btn_frame.grid(row=len(campos), column=0, columnspan=2, pady=20)

        ttk.Button(btn_frame, text="Cancelar", command=self.destroy).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Salvar", command=self._salvar, style="Primary.TButton").pack(side=tk.RIGHT, padx=5)

    def _salvar(self):
        if not self.vars["codigo"].get().strip():
            messagebox.showerror("Erro", "Código é obrigatório")
            return
        if not self.vars["nome"].get().strip():
            messagebox.showerror("Erro", "Nome é obrigatório")
            return

        self.resultado = {
            "codigo": self.vars["codigo"].get().strip(),
            "nome": self.vars["nome"].get().strip(),
            "descricao": self.vars["descricao"].get().strip(),
            "quantidade_estoque": self.vars["quantidade_estoque"].get(),
            "quantidade_minima": self.vars["quantidade_minima"].get(),
            "preco_unitario": self.vars["preco_unitario"].get(),
            "unidade": self.vars["unidade"].get().strip().upper() or "UN"
        }
        self.destroy()

    def _centralizar(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width() // 2) - (self.winfo_width() // 2)
        y = self.master.winfo_y() + (self.master.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")


class HistoricoDialog(tk.Toplevel):
    """Diálogo para mostrar histórico de movimentações"""

    def __init__(self, parent, peca, historico):
        super().__init__(parent)
        self.title(f"Histórico - {peca.nome} ({peca.codigo})")
        self.geometry("700x400")
        self.transient(parent)
        self.grab_set()

        self._criar_interface(peca, historico)
        self._centralizar()

    def _criar_interface(self, peca, historico):
        main = ttk.Frame(self, padding=15)
        main.pack(fill=tk.BOTH, expand=True)

        # Info da peça
        info = ttk.LabelFrame(main, text="Informações da Peça", padding=10)
        info.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(info, text=f"Código: {peca.codigo}  |  Nome: {peca.nome}  |  Estoque Atual: {peca.quantidade_estoque}  |  Mínimo: {peca.quantidade_minima}").pack()

        # Treeview
        columns = ("data", "tipo", "quantidade", "anterior", "posterior", "motivo")
        tree = ttk.Treeview(main, columns=columns, show="headings", height=12)

        tree.heading("data", text="Data/Hora")
        tree.heading("tipo", text="Tipo")
        tree.heading("quantidade", text="Qtd")
        tree.heading("anterior", text="Anterior")
        tree.heading("posterior", text="Posterior")
        tree.heading("motivo", text="Motivo/Ref.")

        tree.column("data", width=150, anchor=tk.CENTER)
        tree.column("tipo", width=80, anchor=tk.CENTER)
        tree.column("quantidade", width=60, anchor=tk.CENTER)
        tree.column("anterior", width=80, anchor=tk.CENTER)
        tree.column("posterior", width=80, anchor=tk.CENTER)
        tree.column("motivo", width=200, anchor=tk.W)

        # Carrega ícones para os tipos de movimento
        icon_entrada = get_icon_safe('box-arrow-down')
        icon_saida = get_icon_safe('box-arrow-up')
        icon_ajuste = get_icon_safe('scales')

        for mov in historico:
            if mov.tipo.value == "ENTRADA":
                tipo_icon = icon_entrada
            elif mov.tipo.value == "SAIDA":
                tipo_icon = icon_saida
            else:
                tipo_icon = icon_ajuste

            tree.insert("", tk.END, values=(
                mov.created_at.strftime("%d/%m/%Y %H:%M"),
                f"{mov.tipo.value}",
                mov.quantidade,
                mov.quantidade_anterior,
                mov.quantidade_posterior,
                f"{mov.motivo}" + (f" (Ref: {mov.referencia_id})" if mov.referencia_id else "")
            ), image=tipo_icon if tipo_icon else '')

        # Configura tag para mostrar ícone na coluna tipo
        if icon_entrada or icon_saida or icon_ajuste:
            tree.tag_configure('with_icon', image='')  # placeholder

        vsb = ttk.Scrollbar(main, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        # Mantém referências dos ícones
        self._icons_ref = [icon_entrada, icon_saida, icon_ajuste]

        ttk.Button(main, text="Fechar", command=self.destroy).pack(pady=10)

    def _centralizar(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width() // 2) - (self.winfo_width() // 2)
        y = self.master.winfo_y() + (self.master.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")


class MaisUsadasDialog(tk.Toplevel):
    """Diálogo para mostrar peças mais usadas"""

    def __init__(self, parent, mais_usadas):
        super().__init__(parent)
        self.title("Peças Mais Utilizadas")
        self.geometry("500x400")
        self.transient(parent)
        self.grab_set()

        main = ttk.Frame(self, padding=15)
        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main, text="Ranking de Peças Mais Utilizadas (Saídas)", style="Header.TLabel").pack(pady=(0, 10))

        columns = ("rank", "codigo", "nome", "total")
        tree = ttk.Treeview(main, columns=columns, show="headings", height=15)

        tree.heading("rank", text="#")
        tree.heading("codigo", text="Código")
        tree.heading("nome", text="Nome")
        tree.heading("total", text="Total Saídas")

        tree.column("rank", width=40, anchor=tk.CENTER)
        tree.column("codigo", width=100, anchor=tk.CENTER)
        tree.column("nome", width=250, anchor=tk.W)
        tree.column("total", width=100, anchor=tk.CENTER)

        for i, (peca, total) in enumerate(mais_usadas, 1):
            tree.insert("", tk.END, values=(i, peca.codigo, peca.nome, total))

        vsb = ttk.Scrollbar(main, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        ttk.Button(main, text="Fechar", command=self.destroy).pack(pady=10)

        self._centralizar()

    def _centralizar(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width() // 2) - (self.winfo_width() // 2)
        y = self.master.winfo_y() + (self.master.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")