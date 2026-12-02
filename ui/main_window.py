"""Janela principal do sistema Eurokar"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from services.estoque_service import EstoqueService
from services.atendimento_service import AtendimentoService, StatusAtendimento
from ui.estoque_screen import EstoqueScreen
from ui.atendimento_screen import AtendimentoScreen
from ui.cliente_screen import ClienteScreen
from ui.recibo_screen import ReciboScreen
from ui.icons import get_icon_safe


class MainWindow:
    """Janela principal com menu de navegação"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Eurokar - Gestão de Estoque e Atendimentos")
        self.root.geometry("1024x700")
        self.root.minsize(900, 600)

        # Configura estilo
        self._configurar_estilo()

        # Serviços
        self.estoque_service = EstoqueService()
        self.atendimento_service = AtendimentoService()

        # Estado atual
        self.current_screen = None

        # Cria interface
        self._criar_menu()
        self._criar_area_conteudo()
        self._criar_statusbar()

        # Mostra tela inicial
        self.mostrar_tela_inicial()

    def _configurar_estilo(self):
        """Configura o estilo visual da aplicação"""
        style = ttk.Style()
        style.theme_use('clam')

        # Cores
        bg_color = "#f0f2f5"
        primary_color = "#2c3e50"
        accent_color = "#3498db"
        success_color = "#27ae60"
        warning_color = "#f39c12"
        danger_color = "#e74c3c"

        self.root.configure(bg=bg_color)

        style.configure("TFrame", background=bg_color)
        style.configure("TLabel", background=bg_color, font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground=primary_color)
        style.configure("Subtitle.TLabel", font=("Segoe UI", 12), foreground="#555")
        style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"), foreground=primary_color)
        style.configure("TButton", font=("Segoe UI", 10), padding=8)
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Menu.TButton", font=("Segoe UI", 11), padding=15, anchor=tk.W)
        style.configure("Danger.TButton", font=("Segoe UI", 10))
        style.configure("Card.TFrame", background="white", relief="solid", borderwidth=1)
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("TEntry", font=("Segoe UI", 10), padding=5)
        style.configure("TCombobox", font=("Segoe UI", 10), padding=5)
        style.configure("TSpinbox", font=("Segoe UI", 10), padding=5)
        style.configure("TLabelframe", background=bg_color, font=("Segoe UI", 10, "bold"))
        style.configure("TLabelframe.Label", background=bg_color, font=("Segoe UI", 10, "bold"))

    def _criar_menu(self):
        """Cria o menu lateral de navegação"""
        # Frame do menu lateral
        self.menu_frame = ttk.Frame(self.root, width=220, style="Card.TFrame")
        self.menu_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        self.menu_frame.pack_propagate(False)

        # Logo/Título
        logo_frame = ttk.Frame(self.menu_frame)
        logo_frame.pack(fill=tk.X, pady=(20, 30), padx=20)

        ttk.Label(logo_frame, text="EUROKAR", style="Title.TLabel").pack()
        ttk.Label(logo_frame, text="Oficina Mecânica", style="Subtitle.TLabel").pack()

        # Separador
        ttk.Separator(self.menu_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=20, pady=10)

        # Botões do menu com ícones
        botoes_menu = [
            ("  Início", "house", self.mostrar_tela_inicial),
            ("  Estoque de Peças", "toolbox", self.mostrar_estoque),
            ("  Clientes", "users-fours", self.mostrar_clientes),
            ("  Atendimentos", "clipboard", self.mostrar_atendimentos),
            ("  Recibos", "file-pdf", self.mostrar_recibos),
        ]

        for texto, icon_name, comando in botoes_menu:
            icon = get_icon_safe(icon_name)
            btn = ttk.Button(
                self.menu_frame,
                text=texto,
                image=icon,
                compound=tk.LEFT,
                command=comando,
                style="Menu.TButton",
                width=22
            )
            if icon:
                btn.image = icon  # Mantém referência
            btn.pack(fill=tk.X, padx=15, pady=5)

        # Separador inferior
        ttk.Separator(self.menu_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=20, pady=10)

        # Info rodapé
        info_frame = ttk.Frame(self.menu_frame)
        info_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=20)
        ttk.Label(info_frame, text="v1.0.0", font=("Segoe UI", 8), foreground="#888").pack()
        ttk.Label(info_frame, text="IFSC - Projeto ADS", font=("Segoe UI", 8), foreground="#888").pack()

    def _criar_area_conteudo(self):
        """Cria a área principal de conteúdo"""
        self.content_frame = ttk.Frame(self.root)
        self.content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

    def _criar_statusbar(self):
        """Cria a barra de status"""
        self.status_frame = ttk.Frame(self.root, height=30)
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=(0, 10))
        self.status_frame.pack_propagate(False)

        self.status_label = ttk.Label(self.status_frame, text="Sistema pronto", font=("Segoe UI", 9))
        self.status_label.pack(side=tk.LEFT, padx=10)

        self.clock_label = ttk.Label(self.status_frame, text="", font=("Segoe UI", 9))
        self.clock_label.pack(side=tk.RIGHT, padx=10)
        self._atualizar_relogio()

    def _atualizar_relogio(self):
        """Atualiza o relógio na statusbar"""
        agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self.clock_label.config(text=agora)
        self.root.after(1000, self._atualizar_relogio)

    def _limpar_conteudo(self):
        """Limpa a área de conteúdo"""
        if self.current_screen:
            self.current_screen.destroy()
            self.current_screen = None
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def _set_status(self, mensagem: str):
        """Atualiza mensagem na statusbar"""
        self.status_label.config(text=mensagem)

    # === Navegação entre telas ===

    def mostrar_tela_inicial(self):
        """Mostra a tela inicial"""
        self._limpar_conteudo()
        self._set_status("Tela inicial")

        # Frame principal
        main = ttk.Frame(self.content_frame)
        main.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Título
        ttk.Label(main, text="Dashboard", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 5))
        ttk.Label(main, text="Visão geral do sistema", style="Subtitle.TLabel").pack(anchor=tk.W, pady=(0, 20))

        # Cards de resumo
        cards_frame = ttk.Frame(main)
        cards_frame.pack(fill=tk.X, pady=10)

        # Busca dados para os cards
        try:
            total_pecas = len(self.estoque_service.listar_todas())
            pecas_baixo = len(self.estoque_service.get_alertas_estoque_baixo())
            total_clientes = len(self.atendimento_service.listar_clientes())
            atendimentos_abertos = len(self.atendimento_service.listar_atendimentos(
                status=StatusAtendimento.ABERTO
            ))
        except:
            total_pecas = pecas_baixo = total_clientes = atendimentos_abertos = 0

        cards = [
            (" Peças Cadastradas", str(total_pecas), "#3498db", "toolbox"),
            (" Estoque Baixo", str(pecas_baixo), "#e74c3c" if pecas_baixo > 0 else "#27ae60", "exclamation-mark"),
            (" Clientes", str(total_clientes), "#27ae60", "users-fours"),
            (" Atendimentos Abertos", str(atendimentos_abertos), "#f39c12", "clipboard"),
        ]

        for i, (titulo, valor, cor, icon_name) in enumerate(cards):
            card = self._criar_card(cards_frame, titulo, valor, cor, icon_name)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            cards_frame.columnconfigure(i, weight=1)

        # Ações rápidas
        ttk.Separator(main, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=20)
        ttk.Label(main, text="Ações Rápidas", style="Header.TLabel").pack(anchor=tk.W, pady=(0, 10))

        acoes_frame = ttk.Frame(main)
        acoes_frame.pack(fill=tk.X)

        acoes = [
            (" Cadastrar Peça", "plus", self.mostrar_estoque),
            (" Novo Cliente", "person-simple-walk", self.mostrar_clientes),
        ]

        for i, (texto, icon_name, comando) in enumerate(acoes):
            icon = get_icon_safe(icon_name)
            btn = ttk.Button(acoes_frame, text=texto, image=icon, compound=tk.LEFT, command=comando, style="Primary.TButton")
            if icon:
                btn.image = icon
            btn.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

    def _criar_card(self, parent, titulo, valor, cor, icon_name=None):
        """Cria um card de estatística"""
        card = ttk.Frame(parent, style="Card.TFrame", padding=20)

        # Barra colorida no topo
        color_bar = tk.Frame(card, height=4, bg=cor)
        color_bar.pack(fill=tk.X, pady=(0, 10))

        # Título com ícone opcional
        if icon_name:
            icon = get_icon_safe(icon_name)
            if icon:
                titulo_frame = ttk.Frame(card)
                titulo_frame.pack(fill=tk.X, anchor=tk.W)
                ttk.Label(titulo_frame, image=icon).pack(side=tk.LEFT, padx=(0, 5))
                titulo_frame.icon = icon
                ttk.Label(titulo_frame, text=titulo, font=("Segoe UI", 10), foreground="#666").pack(side=tk.LEFT, anchor=tk.W)
            else:
                ttk.Label(card, text=titulo, font=("Segoe UI", 10), foreground="#666").pack(anchor=tk.W)
        else:
            ttk.Label(card, text=titulo, font=("Segoe UI", 10), foreground="#666").pack(anchor=tk.W)

        ttk.Label(card, text=valor, font=("Segoe UI", 28, "bold"), foreground=cor).pack(anchor=tk.W)

        return card

    def mostrar_estoque(self):
        """Mostra a tela de estoque"""
        self._limpar_conteudo()
        self.current_screen = EstoqueScreen(self.content_frame, self.estoque_service, self._set_status)
        self.current_screen.pack(fill=tk.BOTH, expand=True)
        self._set_status("Estoque de Peças")

    def mostrar_clientes(self):
        """Mostra a tela de clientes"""
        self._limpar_conteudo()
        self.current_screen = ClienteScreen(self.content_frame, self.atendimento_service, self._set_status)
        self.current_screen.pack(fill=tk.BOTH, expand=True)
        self._set_status("Cadastro de Clientes")

    def mostrar_novo_atendimento(self):
        """Mostra a tela de novo atendimento"""
        self._limpar_conteudo()
        self.current_screen = AtendimentoScreen(
            self.content_frame,
            self.atendimento_service,
            self.estoque_service,
            self._set_status,
            on_concluir=self.mostrar_recibo_atendimento
        )
        self.current_screen.pack(fill=tk.BOTH, expand=True)
        self._set_status("Novo Atendimento")

    def mostrar_atendimentos(self):
        """Mostra a lista de atendimentos"""
        self._limpar_conteudo()
        self.current_screen = AtendimentoScreen(
            self.content_frame,
            self.atendimento_service,
            self.estoque_service,
            self._set_status,
            modo_lista=True,
            on_ver_recibo=self.mostrar_recibo_atendimento
        )
        self.current_screen.pack(fill=tk.BOTH, expand=True)
        self._set_status("Lista de Atendimentos")

    def mostrar_recibos(self):
        """Mostra a tela de recibos"""
        self._limpar_conteudo()
        self.current_screen = ReciboScreen(self.content_frame, self.atendimento_service, self._set_status)
        self.current_screen.pack(fill=tk.BOTH, expand=True)
        self._set_status("Recibos")

    def mostrar_recibo_atendimento(self, atendimento_id: int):
        """Mostra o recibo de um atendimento específico"""
        self._limpar_conteudo()
        self.current_screen = ReciboScreen(
            self.content_frame,
            self.atendimento_service,
            self._set_status,
            atendimento_id=atendimento_id
        )
        self.current_screen.pack(fill=tk.BOTH, expand=True)
        self._set_status(f"Recibo - Atendimento #{atendimento_id}")

    def run(self):
        """Inicia o loop principal"""
        self.root.mainloop()