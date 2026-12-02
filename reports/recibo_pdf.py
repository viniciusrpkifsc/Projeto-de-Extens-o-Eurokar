"""Geração de PDF do Recibo - Eurokar"""

from fpdf import FPDF
from datetime import datetime


class ReciboPDF(FPDF):
    """Classe personalizada para gerar recibo em PDF"""

    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        """Cabeçalho do PDF"""
        if self.page_no() == 1:
            # Logo/Nome da empresa
            self.set_font('Helvetica', 'B', 20)
            self.set_text_color(44, 62, 80)  # #2c3e50
            self.cell(0, 12, 'EUROKAR', align='C', new_x="LMARGIN", new_y="NEXT")

            self.set_font('Helvetica', '', 11)
            self.set_text_color(100, 100, 100)
            self.cell(0, 7, 'Oficina Mecânica', align='C', new_x="LMARGIN", new_y="NEXT")

            self.set_font('Helvetica', 'I', 9)
            self.cell(0, 6, 'Recibo de Serviço / Orçamento (Documento Não Fiscal)', align='C', new_x="LMARGIN", new_y="NEXT")

            # Linha separadora
            self.set_draw_color(44, 62, 80)
            self.set_line_width(0.8)
            self.line(10, self.get_y() + 2, 200, self.get_y() + 2)
            self.ln(8)

    def footer(self):
        """Rodapé do PDF"""
        self.set_y(-25)
        self.set_draw_color(150, 150, 150)
        self.set_line_width(0.3)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(3)

        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 5, 'Este é um recibo de serviço / orçamento. Não possui validade fiscal (não é nota fiscal).', align='C', new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 5, f'Emitido em {datetime.now().strftime("%d/%m/%Y às %H:%M")} - Eurokar Oficina Mecânica', align='C', new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 5, 'Obrigado pela preferência!', align='C', new_x="LMARGIN", new_y="NEXT")


def gerar_recibo_pdf(dados: dict, arquivo_saida: str):
    """
    Gera o PDF do recibo

    Args:
        dados: Dicionário com dados do recibo (retorno de AtendimentoService.get_dados_recibo)
        arquivo_saida: Caminho do arquivo PDF a ser gerado
    """
    pdf = ReciboPDF()
    pdf.add_page()

    at = dados['atendimento']
    cli = dados['cliente']
    pecas = dados['pecas']

    # === Dados do Atendimento ===
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(44, 62, 80)
    pdf.cell(0, 7, 'DADOS DO ATENDIMENTO', new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(52, 152, 219)
    pdf.set_line_width(0.4)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)

    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(50, 50, 50)

    # Info em duas colunas
    y_inicio = pdf.get_y()
    pdf.set_font('Helvetica', 'B', 10)
    pdf.cell(95, 6, f'Nº Atendimento: #{at["id"]}', new_x="LMARGIN", new_y="NEXT")
    pdf.set_font('Helvetica', '', 10)
    pdf.cell(95, 6, f'Data: {at["created_at"].strftime("%d/%m/%Y %H:%M")}', new_x="LMARGIN", new_y="NEXT")

    if at['concluido_at']:
        pdf.set_font('Helvetica', 'B', 10)
        pdf.cell(95, 6, f'Concluído em: {at["concluido_at"].strftime("%d/%m/%Y %H:%M")}', new_x="LMARGIN", new_y="NEXT")

    pdf.set_font('Helvetica', '', 10)
    pdf.cell(95, 6, f'Status: {at["status"]}', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # === Dados do Cliente ===
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(44, 62, 80)
    pdf.cell(0, 7, 'DADOS DO CLIENTE', new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(52, 152, 219)
    pdf.set_line_width(0.4)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)

    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(0, 6, f'Nome: {cli["nome"]}', new_x="LMARGIN", new_y="NEXT")

    if cli['telefone']:
        pdf.cell(0, 6, f'Telefone: {cli["telefone"]}', new_x="LMARGIN", new_y="NEXT")
    if cli['email']:
        pdf.cell(0, 6, f'E-mail: {cli["email"]}', new_x="LMARGIN", new_y="NEXT")
    if cli['endereco']:
        pdf.cell(0, 6, f'Endereço: {cli["endereco"]}', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # === Dados do Veículo ===
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(44, 62, 80)
    pdf.cell(0, 7, 'DADOS DO VEÍCULO', new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(52, 152, 219)
    pdf.set_line_width(0.4)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)

    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(50, 50, 50)

    veiculo = f"{cli['veiculo_marca'] or ''} {cli['veiculo_modelo'] or ''}".strip()
    if cli['veiculo_ano']:
        veiculo += f" ({cli['veiculo_ano']})"
    if cli['veiculo_cor']:
        veiculo += f" - {cli['veiculo_cor']}"
    if cli['veiculo_placa']:
        veiculo += f" - Placa: {cli['veiculo_placa']}"

    pdf.cell(0, 6, f'Veículo: {veiculo or "Não informado"}', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # === Descrição do Serviço ===
    if at['descricao']:
        pdf.set_font('Helvetica', 'B', 11)
        pdf.set_text_color(44, 62, 80)
        pdf.cell(0, 7, 'DESCRIÇÃO DO SERVIÇO', new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(52, 152, 219)
        pdf.set_line_width(0.4)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)

        pdf.set_font('Helvetica', '', 10)
        pdf.set_text_color(50, 50, 50)
        pdf.multi_cell(0, 6, at['descricao'])
        pdf.ln(5)

    # === Peças Utilizadas ===
    if pecas:
        pdf.set_font('Helvetica', 'B', 11)
        pdf.set_text_color(44, 62, 80)
        pdf.cell(0, 7, 'PEÇAS UTILIZADAS', new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(52, 152, 219)
        pdf.set_line_width(0.4)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)

        # Cabeçalho da tabela
        pdf.set_font('Helvetica', 'B', 9)
        pdf.set_fill_color(44, 62, 80)
        pdf.set_text_color(255, 255, 255)

        col_widths = [12, 28, 60, 15, 35, 30]
        headers = ['Item', 'Código', 'Descrição', 'Qtd', 'Vl. Unit.', 'Subtotal']

        for i, (w, h) in enumerate(zip(col_widths, headers)):
            pdf.cell(w, 8, h, border=1, align='C', fill=True)
        pdf.ln()

        # Linhas da tabela
        pdf.set_font('Helvetica', '', 9)
        pdf.set_text_color(50, 50, 50)
        pdf.set_fill_color(245, 245, 245)

        fill = False
        for i, p in enumerate(pecas, 1):
            if pdf.get_y() > 250:
                pdf.add_page()
                # Repete cabeçalho
                pdf.set_font('Helvetica', 'B', 9)
                pdf.set_fill_color(44, 62, 80)
                pdf.set_text_color(255, 255, 255)
                for w, h in zip(col_widths, headers):
                    pdf.cell(w, 8, h, border=1, align='C', fill=True)
                pdf.ln()
                pdf.set_font('Helvetica', '', 9)
                pdf.set_text_color(50, 50, 50)
                pdf.set_fill_color(245, 245, 245)
                fill = False

            row_data = [
                str(i),
                p['codigo'],
                p['nome'][:35],
                str(p['quantidade']),
                f"R$ {p['preco_unitario']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                f"R$ {p['subtotal']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            ]

            for j, (w, val) in enumerate(zip(col_widths, row_data)):
                align = 'C' if j in [0, 3] else 'R' if j in [4, 5] else 'L'
                pdf.cell(w, 7, val, border=1, align=align, fill=fill)
            pdf.ln()
            fill = not fill

        # Linha de total das peças
        pdf.set_font('Helvetica', 'B', 9)
        pdf.set_text_color(50, 50, 50)
        total_pecas = sum(p['subtotal'] for p in pecas)
        pdf.cell(sum(col_widths[:-1]), 7, 'Total Peças:', border=1, align='R', fill=True)
        pdf.cell(col_widths[-1], 7, f"R$ {total_pecas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), border=1, align='R', fill=True)
        pdf.ln(8)

    # === Valores Finais ===
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(44, 62, 80)
    pdf.cell(0, 7, 'VALORES', new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(52, 152, 219)
    pdf.set_line_width(0.4)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)

    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(50, 50, 50)

    # Mão de obra
    pdf.cell(120, 8, 'Mão de Obra:', align='L')
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(39, 174, 96)
    pdf.cell(0, 8, f"R$ {at['valor_mao_obra']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), align='R', new_x="LMARGIN", new_y="NEXT")

    # Peças
    if pecas:
        pdf.set_font('Helvetica', '', 11)
        pdf.set_text_color(50, 50, 50)
        pdf.cell(120, 8, 'Peças:', align='L')
        pdf.set_font('Helvetica', 'B', 11)
        pdf.set_text_color(39, 174, 96)
        pdf.cell(0, 8, f"R$ {total_pecas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), align='R', new_x="LMARGIN", new_y="NEXT")

    # Linha separadora
    pdf.set_draw_color(150, 150, 150)
    pdf.set_line_width(0.5)
    pdf.line(100, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2)

    # Total
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(231, 76, 60)
    pdf.cell(120, 10, 'TOTAL:', align='L')
    pdf.cell(0, 10, f"R$ {at['valor_total']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), align='R', new_x="LMARGIN", new_y="NEXT")

    pdf.ln(8)

    # === Observações ===
    if at['observacoes']:
        pdf.set_font('Helvetica', 'B', 11)
        pdf.set_text_color(44, 62, 80)
        pdf.cell(0, 7, 'OBSERVAÇÕES', new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(52, 152, 219)
        pdf.set_line_width(0.4)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)

        pdf.set_font('Helvetica', '', 10)
        pdf.set_text_color(50, 50, 50)
        pdf.multi_cell(0, 6, at['observacoes'])
        pdf.ln(5)

    # Salva
    pdf.output(arquivo_saida)