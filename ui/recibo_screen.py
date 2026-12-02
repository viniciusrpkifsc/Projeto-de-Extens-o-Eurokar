"""Tela de Recibo/Pré-visualização"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from services.atendimento_service import AtendimentoService
from reports.recibo_pdf import gerar_recibo_pdf
from ui.icons import get_icon_safe


class ReciboScreen(ttk.Frame):
    """Tela para visualização e geração de recibos"""

    def __init__(self, parent, atendimento_service: AtendimentoService,
                 status_callback, atendimento_id=None):
        super().__init__(parent)
        self.atendimento_service = atendimento_service
        self.set_status = status_callback
        self.atendimento_id = atendimento_id
        self.dados_recibo = None

        self._criar_interface()
        if atendimento_id:
            self.carregar_recibo(atendimento_id)

    def _criar_interface(self):
        """Cria a interface da tela de recibo"""
        # Toolbar
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(toolbar, text="Recibo / Orçamento", style="Header.TLabel").pack(side=tk.LEFT)

        # Busca
        busca_frame = ttk.Frame(toolbar)
        busca_frame.pack(side=tk.LEFT, padx=20)

        ttk.Label(busca_frame, text="Buscar:").pack(side=tk.LEFT, padx=(0, 5))
        self.busca_var = tk.StringVar()
        self.busca_entry = ttk.Entry(busca_frame, textvariable=self.busca_var, width=30)
        self.busca_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.busca_entry.bind('<KeyRelease>', lambda e: self._filtrar_atendimentos())
        self.busca_entry.bind('<Return>', lambda e: self._filtrar_atendimentos())

        # Seletor de atendimento (se não veio por parâmetro)
        if not self.atendimento_id:
            select_frame = ttk.Frame(toolbar)
            select_frame.pack(side=tk.LEFT, padx=20)

            ttk.Label(select_frame, text="Atendimento:").pack(side=tk.LEFT, padx=(0, 5))
            self.atendimento_var = tk.StringVar()
            self.atendimento_combo = ttk.Combobox(select_frame, textvariable=self.atendimento_var,
                                                   width=40, state="readonly")
            self.atendimento_combo.pack(side=tk.LEFT, padx=(0, 10))
            self.atendimento_combo.bind('<<ComboboxSelected>>', self._on_atendimento_selecionado)
            self._carregar_atendimentos_combo()

            icon_carregar = get_icon_safe('box-arrow-down')
            btn_carregar = ttk.Button(select_frame, text=" Carregar", image=icon_carregar, compound=tk.LEFT, command=self._carregar_selecionado)
            if icon_carregar: btn_carregar.image = icon_carregar
            btn_carregar.pack(side=tk.LEFT)

        # Botões de ação com ícones
        btn_frame = ttk.Frame(toolbar)
        btn_frame.pack(side=tk.RIGHT)

        icon_pdf = get_icon_safe('file-pdf')
        icon_copiar = get_icon_safe('clipboard')
        icon_atualizar = get_icon_safe('export')

        btn_pdf = ttk.Button(btn_frame, text=" Imprimir / Salvar PDF", image=icon_pdf, compound=tk.LEFT, command=self._gerar_pdf, style="Primary.TButton")
        if icon_pdf: btn_pdf.image = icon_pdf
        btn_pdf.pack(side=tk.LEFT, padx=2)

        btn_copiar = ttk.Button(btn_frame, text=" Copiar Texto", image=icon_copiar, compound=tk.LEFT, command=self._copiar_texto)
        if icon_copiar: btn_copiar.image = icon_copiar
        btn_copiar.pack(side=tk.LEFT, padx=2)

        btn_atualizar = ttk.Button(btn_frame, text=" Atualizar", image=icon_atualizar, compound=tk.LEFT, command=self._atualizar)
        if icon_atualizar: btn_atualizar.image = icon_atualizar
        btn_atualizar.pack(side=tk.LEFT, padx=2)

        # Área de pré-visualização
        preview_frame = ttk.LabelFrame(self, text="Pré-visualização do Recibo", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True)

        # Text widget com scroll para o recibo
        text_frame = ttk.Frame(preview_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.recibo_text = tk.Text(text_frame, font=("Consolas", 10), wrap=tk.WORD,
                                   bg="white", fg="#2c3e50", padx=20, pady=20)
        vsb = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.recibo_text.yview)
        self.recibo_text.configure(yscrollcommand=vsb.set)

        self.recibo_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        # Configura tags para formatação
        self.recibo_text.tag_configure("titulo", font=("Consolas", 16, "bold"), justify=tk.CENTER)
        self.recibo_text.tag_configure("subtitulo", font=("Consolas", 12, "bold"), justify=tk.CENTER)
        self.recibo_text.tag_configure("normal", font=("Consolas", 10))
        self.recibo_text.tag_configure("negrito", font=("Consolas", 10, "bold"))
        self.recibo_text.tag_configure("valor", font=("Consolas", 10, "bold"), foreground="#27ae60")
        self.recibo_text.tag_configure("total", font=("Consolas", 14, "bold"), foreground="#e74c3c", justify=tk.RIGHT)
        self.recibo_text.tag_configure("linha", font=("Consolas", 10))
        self.recibo_text.tag_configure("cabecalho", font=("Consolas", 10, "bold"), underline=True)
        self.recibo_text.tag_configure("rodape", font=("Consolas", 9), foreground="#666", justify=tk.CENTER)

    def _carregar_atendimentos_combo(self, busca: str = ""):
        """Carrega atendimentos no combobox"""
        atendimentos = self.atendimento_service.listar_atendimentos(busca=busca)
        self.atendimentos_map = {}
        valores = []
        for at in atendimentos:
            cliente = self.atendimento_service.buscar_cliente_por_id(at.cliente_id)
            display = f"#{at.id} - {cliente.nome if cliente else 'Desconhecido'} - {at.created_at.strftime('%d/%m/%Y')} - {at.status.value}"
            self.atendimentos_map[display] = at.id
            valores.append(display)
        self.atendimento_combo['values'] = valores

    def _filtrar_atendimentos(self):
        """Filtra atendimentos baseado na busca"""
        busca = self.busca_var.get().strip()
        self._carregar_atendimentos_combo(busca=busca)

    def _on_atendimento_selecionado(self, event=None):
        display = self.atendimento_var.get()
        if display in self.atendimentos_map:
            self.atendimento_id = self.atendimentos_map[display]

    def _carregar_selecionado(self):
        if self.atendimento_id:
            self.carregar_recibo(self.atendimento_id)

    def _atualizar(self):
        if self.atendimento_id:
            self.carregar_recibo(self.atendimento_id)
        else:
            self._carregar_atendimentos_combo()

    def carregar_recibo(self, atendimento_id: int):
        """Carrega e exibe o recibo"""
        try:
            self.dados_recibo = self.atendimento_service.get_dados_recibo(atendimento_id)
            self._exibir_recibo()
            self.set_status(f"Recibo do atendimento #{atendimento_id} carregado")
        except ValueError as e:
            messagebox.showerror("Erro", str(e))
            self.recibo_text.delete("1.0", tk.END)
            self.recibo_text.insert("1.0", f"Erro ao carregar recibo: {e}")

    def _exibir_recibo(self):
        """Exibe o recibo formatado no text widget"""
        self.recibo_text.delete("1.0", tk.END)
        d = self.dados_recibo

        at = d['atendimento']
        cli = d['cliente']
        pecas = d['pecas']

        # Cabeçalho
        self._add_linha("=" * 60, "titulo")
        self._add_linha("EUROKAR - OFICINA MECÂNICA", "titulo")
        self._add_linha("Recibo de Serviço / Orçamento (Documento Não Fiscal)", "subtitulo")
        self._add_linha("=" * 60, "titulo")
        self._add_linha("")

        # Dados do atendimento
        self._add_linha(f"Nº Atendimento: #{at['id']}", "negrito")
        self._add_linha(f"Data: {at['created_at'].strftime('%d/%m/%Y %H:%M')}", "normal")
        if at['concluido_at']:
            self._add_linha(f"Concluído em: {at['concluido_at'].strftime('%d/%m/%Y %H:%M')}", "normal")
        self._add_linha(f"Status: {at['status']}", "normal")
        self._add_linha("")

        # Dados do cliente
        self._add_linha("-" * 60, "normal")
        self._add_linha("DADOS DO CLIENTE", "cabecalho")
        self._add_linha("-" * 60, "normal")
        self._add_linha(f"Nome: {cli['nome']}", "normal")
        if cli['telefone']:
            self._add_linha(f"Telefone: {cli['telefone']}", "normal")
        if cli['email']:
            self._add_linha(f"E-mail: {cli['email']}", "normal")
        if cli['endereco']:
            self._add_linha(f"Endereço: {cli['endereco']}", "normal")
        self._add_linha("")

        # Dados do veículo
        self._add_linha("-" * 60, "normal")
        self._add_linha("DADOS DO VEÍCULO", "cabecalho")
        self._add_linha("-" * 60, "normal")
        veiculo = f"{cli['veiculo_marca'] or ''} {cli['veiculo_modelo'] or ''}".strip()
        if cli['veiculo_ano']:
            veiculo += f" ({cli['veiculo_ano']})"
        if cli['veiculo_cor']:
            veiculo += f" - {cli['veiculo_cor']}"
        if cli['veiculo_placa']:
            veiculo += f" - Placa: {cli['veiculo_placa']}"
        self._add_linha(f"Veículo: {veiculo or 'Não informado'}", "normal")
        self._add_linha("")

        # Descrição do serviço
        if at['descricao']:
            self._add_linha("-" * 60, "normal")
            self._add_linha("DESCRIÇÃO DO SERVIÇO", "cabecalho")
            self._add_linha("-" * 60, "normal")
            self._add_linha(at['descricao'], "normal")
            self._add_linha("")

        # Peças utilizadas
        if pecas:
            self._add_linha("-" * 60, "normal")
            self._add_linha("PEÇAS UTILIZADAS", "cabecalho")
            self._add_linha("-" * 60, "normal")
            self._add_linha(f"{'Item':<4} {'Código':<15} {'Descrição':<25} {'Qtd':>4} {'Vl. Unit.':>12} {'Subtotal':>12}", "cabecalho")
            self._add_linha("-" * 60, "normal")

            for i, p in enumerate(pecas, 1):
                linha = f"{i:<4} {p['codigo']:<15} {p['nome'][:25]:<25} {p['quantidade']:>4} "
                linha += f"R$ {p['preco_unitario']:>10,.2f} R$ {p['subtotal']:>10,.2f}"
                linha = linha.replace(",", "X").replace(".", ",").replace("X", ".")
                self._add_linha(linha, "linha")

            self._add_linha("-" * 60, "normal")

        # Valores
        self._add_linha("", "normal")
        self._add_linha(f"{'Mão de Obra:':<40} R$ {at['valor_mao_obra']:>10,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), "valor")
        if pecas:
            total_pecas = sum(p['subtotal'] for p in pecas)
            self._add_linha(f"{'Peças:':<40} R$ {total_pecas:>10,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), "valor")
        self._add_linha("-" * 60, "normal")
        self._add_linha(f"{'TOTAL:':<40} R$ {at['valor_total']:>10,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), "total")
        self._add_linha("=" * 60, "normal")
        self._add_linha("")

        # Observações
        if at['observacoes']:
            self._add_linha("-" * 60, "normal")
            self._add_linha("OBSERVAÇÕES", "cabecalho")
            self._add_linha("-" * 60, "normal")
            self._add_linha(at['observacoes'], "normal")
            self._add_linha("")

        # Rodapé
        self._add_linha("=" * 60, "normal")
        self._add_linha("Este é um recibo de serviço / orçamento.", "rodape")
        self._add_linha("Não possui validade fiscal (não é nota fiscal).", "rodape")
        self._add_linha(f"Emitido em {datetime.now().strftime('%d/%m/%Y às %H:%M')}", "rodape")
        self._add_linha("Eurokar Oficina Mecânica - Obrigado pela preferência!", "rodape")

    def _add_linha(self, texto, tag="normal"):
        """Adiciona uma linha ao text widget"""
        self.recibo_text.insert(tk.END, texto + "\n", tag)

    def _gerar_pdf(self):
        """Gera PDF do recibo"""
        if not self.dados_recibo:
            messagebox.showwarning("Aviso", "Nenhum recibo carregado")
            return

        # Pede local para salvar
        arquivo = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile=f"recibo_{self.dados_recibo['atendimento']['id']}_{datetime.now().strftime('%Y%m%d')}.pdf",
            title="Salvar Recibo como PDF"
        )

        if arquivo:
            try:
                gerar_recibo_pdf(self.dados_recibo, arquivo)
                messagebox.showinfo("Sucesso", f"Recibo salvo em:\n{arquivo}")
                self.set_status(f"PDF gerado: {arquivo}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao gerar PDF: {e}")

    def _copiar_texto(self):
        """Copia o texto do recibo para a área de transferência"""
        if not self.dados_recibo:
            messagebox.showwarning("Aviso", "Nenhum recibo carregado")
            return

        texto = self.recibo_text.get("1.0", tk.END)
        self.clipboard_clear()
        self.clipboard_append(texto)
        messagebox.showinfo("Sucesso", "Recibo copiado para a área de transferência!")