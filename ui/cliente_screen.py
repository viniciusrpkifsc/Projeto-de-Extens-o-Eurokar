"""Tela de Cadastro de Clientes"""

import tkinter as tk
from tkinter import ttk, messagebox

from models.cliente import Cliente
from services.atendimento_service import AtendimentoService
from ui.icons import get_icon_safe


class ClienteScreen(ttk.Frame):
    """Tela para cadastro e gestão de clientes"""

    def __init__(self, parent, atendimento_service: AtendimentoService, status_callback):
        super().__init__(parent)
        self.atendimento_service = atendimento_service
        self.set_status = status_callback
        self._criar_interface()
        self.carregar_lista()

    def _criar_interface(self):
        """Cria a interface da tela de clientes"""
        # Toolbar
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(toolbar, text="Cadastro de Clientes", style="Header.TLabel").pack(side=tk.LEFT)

        # Busca
        busca_frame = ttk.Frame(toolbar)
        busca_frame.pack(side=tk.RIGHT)

        ttk.Label(busca_frame, text="Buscar:").pack(side=tk.LEFT, padx=(0, 5))
        self.busca_var = tk.StringVar()
        self.busca_entry = ttk.Entry(busca_frame, textvariable=self.busca_var, width=30)
        self.busca_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.busca_entry.bind('<KeyRelease>', lambda e: self.carregar_lista())
        self.busca_entry.bind('<Return>', lambda e: self.carregar_lista())

        # Botões de ação com ícones
        botoes_frame = ttk.Frame(toolbar)
        botoes_frame.pack(side=tk.RIGHT, padx=10)

        botoes = [
            (" Novo Cliente", "person-simple-walk", self.novo_cliente, "Primary.TButton"),
            (" Editar", "pencil-simple", self.editar_cliente, None),
            (" Atendimentos", "clipboard", self.ver_atendimentos, None),
            (" Excluir", "x-circle", self.excluir_cliente, None),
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

        columns = ("nome", "telefone", "email", "veiculo", "placa")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("nome", text="Nome")
        self.tree.heading("telefone", text="Telefone")
        self.tree.heading("email", text="E-mail")
        self.tree.heading("veiculo", text="Veículo")
        self.tree.heading("placa", text="Placa")

        self.tree.column("nome", width=200, anchor=tk.W)
        self.tree.column("telefone", width=130, anchor=tk.CENTER)
        self.tree.column("email", width=200, anchor=tk.W)
        self.tree.column("veiculo", width=200, anchor=tk.W)
        self.tree.column("placa", width=100, anchor=tk.CENTER)

        vsb = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        # Bind duplo clique
        self.tree.bind('<Double-1>', lambda e: self.editar_cliente())

        # Menu de contexto
        self._criar_menu_contexto()

        # Barra de info
        info_frame = ttk.Frame(self)
        info_frame.pack(fill=tk.X, pady=(10, 0))
        self.info_label = ttk.Label(info_frame, text="", font=("Segoe UI", 9), foreground="#666")
        self.info_label.pack(side=tk.LEFT)

    def _criar_menu_contexto(self):
        """Cria menu de contexto"""
        self.context_menu = tk.Menu(self, tearoff=0)

        self._ctx_icons = {
            'editar': get_icon_safe('pencil-simple'),
            'atendimentos': get_icon_safe('clipboard'),
            'excluir': get_icon_safe('x-circle'),
        }

        self.context_menu.add_command(label=" Editar", image=self._ctx_icons.get('editar'), compound=tk.LEFT, command=self.editar_cliente)
        self.context_menu.add_command(label=" Ver Atendimentos", image=self._ctx_icons.get('atendimentos'), compound=tk.LEFT, command=self.ver_atendimentos)
        self.context_menu.add_separator()
        self.context_menu.add_command(label=" Excluir", image=self._ctx_icons.get('excluir'), compound=tk.LEFT, command=self.excluir_cliente)

        self.tree.bind('<Button-3>', self._mostrar_menu_contexto)

    def _mostrar_menu_contexto(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.tk_popup(event.x_root, event.y_root)

    def carregar_lista(self):
        """Carrega a lista de clientes"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        busca = self.busca_var.get().strip()
        clientes = self.atendimento_service.listar_clientes(busca=busca)

        for cliente in clientes:
            veiculo = f"{cliente.veiculo_marca or ''} {cliente.veiculo_modelo or ''}".strip()
            if cliente.veiculo_ano:
                veiculo += f" ({cliente.veiculo_ano})"
            if cliente.veiculo_cor:
                veiculo += f" - {cliente.veiculo_cor}"

            self.tree.insert("", tk.END, values=(
                cliente.nome,
                cliente.telefone or "-",
                cliente.email or "-",
                veiculo or "-",
                cliente.veiculo_placa or "-"
            ), iid=str(cliente.id))

        self.info_label.config(text=f"Total: {len(clientes)} cliente(s)")

    def _get_cliente_selecionado(self) -> Cliente:
        selection = self.tree.selection()
        if not selection:
            return None
        cliente_id = int(selection[0])
        return self.atendimento_service.buscar_cliente_por_id(cliente_id)

    # === Ações ===

    def novo_cliente(self):
        dialog = ClienteDialog(self, "Novo Cliente")
        self.wait_window(dialog)
        if dialog.resultado:
            try:
                self.atendimento_service.criar_cliente(**dialog.resultado)
                self.carregar_lista()
                self.set_status("Cliente cadastrado com sucesso")
                messagebox.showinfo("Sucesso", "Cliente cadastrado com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", str(e))

    def editar_cliente(self):
        cliente = self._get_cliente_selecionado()
        if not cliente:
            messagebox.showwarning("Aviso", "Selecione um cliente para editar")
            return

        dialog = ClienteDialog(self, "Editar Cliente", cliente)
        self.wait_window(dialog)
        if dialog.resultado:
            try:
                self.atendimento_service.atualizar_cliente(cliente.id, **dialog.resultado)
                self.carregar_lista()
                self.set_status("Cliente atualizado com sucesso")
                messagebox.showinfo("Sucesso", "Cliente atualizado com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", str(e))

    def ver_atendimentos(self):
        cliente = self._get_cliente_selecionado()
        if not cliente:
            messagebox.showwarning("Aviso", "Selecione um cliente")
            return

        AtendimentosClienteDialog(self, self.atendimento_service, cliente)

    def excluir_cliente(self):
        cliente = self._get_cliente_selecionado()
        if not cliente:
            messagebox.showwarning("Aviso", "Selecione um cliente")
            return

        # Verifica se tem atendimentos
        atendimentos = self.atendimento_service.listar_atendimentos(cliente_id=cliente.id)
        if atendimentos:
            messagebox.showerror("Erro",
                f"Não é possível excluir cliente com {len(atendimentos)} atendimento(s) vinculado(s).\n"
                "Exclua os atendimentos primeiro.")
            return

        if messagebox.askyesno("Confirmar", f"Excluir cliente '{cliente.nome}'?\nEsta ação não pode ser desfeita."):
            try:
                # Precisa acessar a sessão diretamente para excluir
                from database.db import get_session
                session = get_session()
                session.delete(cliente)
                session.commit()
                self.carregar_lista()
                self.set_status("Cliente excluído")
                messagebox.showinfo("Sucesso", "Cliente excluído com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", str(e))


class ClienteDialog(tk.Toplevel):
    """Diálogo para cadastro/edição de cliente"""

    def __init__(self, parent, titulo, cliente=None):
        super().__init__(parent)
        self.title(titulo)
        self.geometry("500x550")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.cliente = cliente
        self.resultado = None

        self._criar_campos()
        self._centralizar()

    def _criar_campos(self):
        main = ttk.Frame(self, padding=20)
        main.pack(fill=tk.BOTH, expand=True)

        # Dados Pessoais
        ttk.Label(main, text="Dados Pessoais", style="Header.TLabel").grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))

        campos_pessoais = [
            ("Nome*", "nome", ""),
            ("Telefone", "telefone", ""),
            ("E-mail", "email", ""),
            ("Endereço", "endereco", ""),
        ]

        self.vars = {}

        for i, (label, key, default) in enumerate(campos_pessoais):
            ttk.Label(main, text=label).grid(row=i+1, column=0, sticky=tk.W, pady=5)
            var = tk.StringVar(value=getattr(self.cliente, key, default) if self.cliente else default)
            ttk.Entry(main, textvariable=var, width=35).grid(row=i+1, column=1, pady=5, sticky=tk.W)
            self.vars[key] = var

        # Separador
        ttk.Separator(main, orient=tk.HORIZONTAL).grid(row=5, column=0, columnspan=2, sticky="ew", pady=15)

        # Dados do Veículo
        ttk.Label(main, text="Dados do Veículo", style="Header.TLabel").grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))

        campos_veiculo = [
            ("Marca", "veiculo_marca", ""),
            ("Modelo", "veiculo_modelo", ""),
            ("Ano", "veiculo_ano", ""),
            ("Placa", "veiculo_placa", ""),
            ("Cor", "veiculo_cor", ""),
        ]

        for i, (label, key, default) in enumerate(campos_veiculo):
            row = i + 7
            ttk.Label(main, text=label).grid(row=row, column=0, sticky=tk.W, pady=5)

            if key == "veiculo_ano":
                var = tk.StringVar(value=str(getattr(self.cliente, key, default) or "") if self.cliente else "")
                ttk.Entry(main, textvariable=var, width=35).grid(row=row, column=1, pady=5, sticky=tk.W)
            else:
                var = tk.StringVar(value=getattr(self.cliente, key, default) or "" if self.cliente else "")
                ttk.Entry(main, textvariable=var, width=35).grid(row=row, column=1, pady=5, sticky=tk.W)

            self.vars[key] = var

        # Botões com ícones
        btn_frame = ttk.Frame(main)
        btn_frame.grid(row=13, column=0, columnspan=2, pady=20)

        icon_cancelar = get_icon_safe('x-circle')
        icon_salvar = get_icon_safe('floppy-disk')

        btn_cancelar = ttk.Button(btn_frame, text=" Cancelar", image=icon_cancelar, compound=tk.LEFT, command=self.destroy)
        if icon_cancelar: btn_cancelar.image = icon_cancelar
        btn_cancelar.pack(side=tk.RIGHT, padx=5)

        btn_salvar = ttk.Button(btn_frame, text=" Salvar", image=icon_salvar, compound=tk.LEFT, command=self._salvar, style="Primary.TButton")
        if icon_salvar: btn_salvar.image = icon_salvar
        btn_salvar.pack(side=tk.RIGHT, padx=5)

    def _salvar(self):
        if not self.vars["nome"].get().strip():
            messagebox.showerror("Erro", "Nome é obrigatório")
            return

        # Valida ano se preenchido
        ano = None
        if self.vars["veiculo_ano"].get().strip():
            try:
                ano = int(self.vars["veiculo_ano"].get())
                if ano < 1900 or ano > 2100:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Erro", "Ano inválido")
                return

        self.resultado = {
            "nome": self.vars["nome"].get().strip(),
            "telefone": self.vars["telefone"].get().strip(),
            "email": self.vars["email"].get().strip(),
            "endereco": self.vars["endereco"].get().strip(),
            "veiculo_marca": self.vars["veiculo_marca"].get().strip(),
            "veiculo_modelo": self.vars["veiculo_modelo"].get().strip(),
            "veiculo_ano": ano,
            "veiculo_placa": self.vars["veiculo_placa"].get().strip().upper(),
            "veiculo_cor": self.vars["veiculo_cor"].get().strip()
        }
        self.destroy()

    def _centralizar(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width() // 2) - (self.winfo_width() // 2)
        y = self.master.winfo_y() + (self.master.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")


class AtendimentosClienteDialog(tk.Toplevel):
    """Diálogo para mostrar atendimentos de um cliente"""

    def __init__(self, parent, atendimento_service, cliente):
        super().__init__(parent)
        self.title(f"Atendimentos - {cliente.nome}")
        self.geometry("700x400")
        self.transient(parent)
        self.grab_set()

        self.atendimento_service = atendimento_service
        self.cliente = cliente

        self._criar_interface()
        self._centralizar()

    def _criar_interface(self):
        main = ttk.Frame(self, padding=15)
        main.pack(fill=tk.BOTH, expand=True)

        # Info do cliente
        info = ttk.LabelFrame(main, text="Cliente", padding=10)
        info.pack(fill=tk.X, pady=(0, 10))

        veiculo = f"{self.cliente.veiculo_marca or ''} {self.cliente.veiculo_modelo or ''}".strip()
        if self.cliente.veiculo_ano:
            veiculo += f" ({self.cliente.veiculo_ano})"
        ttk.Label(info, text=f"{self.cliente.nome}  |  {self.cliente.telefone or 'Sem telefone'}  |  {veiculo or 'Sem veículo'}").pack()

        # Treeview
        columns = ("data", "status", "descricao", "mao_obra", "total")
        tree = ttk.Treeview(main, columns=columns, show="headings", height=12)

        tree.heading("data", text="Data")
        tree.heading("status", text="Status")
        tree.heading("descricao", text="Descrição")
        tree.heading("mao_obra", text="Mão de Obra")
        tree.heading("total", text="Total")

        tree.column("data", width=130, anchor=tk.CENTER)
        tree.column("status", width=100, anchor=tk.CENTER)
        tree.column("descricao", width=250, anchor=tk.W)
        tree.column("mao_obra", width=100, anchor=tk.E)
        tree.column("total", width=100, anchor=tk.E)

        atendimentos = self.atendimento_service.listar_atendimentos(cliente_id=self.cliente.id)

        for at in atendimentos:
            status_colors = {
                "ABERTO": "#0026FF", 
                "EM_ANDAMENTO": "#FFD700",
                "CONCLUIDO": "#32CD32",
                "CANCELADO": "#FF4500"
            }
            tree.insert("", tk.END, values=(
                at.created_at.strftime("%d/%m/%Y %H:%M"),
                f"{status_colors.get(at.status.value, '')} {at.status.value}",
                at.descricao or "-",
                f"R$ {at.valor_mao_obra:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                f"R$ {at.valor_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            ))

        vsb = ttk.Scrollbar(main, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        ttk.Button(main, text="Fechar", command=self.destroy).pack(pady=10)

    def _centralizar(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width() // 2) - (self.winfo_width() // 2)
        y = self.master.winfo_y() + (self.master.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")