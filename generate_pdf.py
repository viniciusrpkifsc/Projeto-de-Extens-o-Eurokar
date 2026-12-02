#!/usr/bin/env python
"""
Script para combinar os 3 arquivos de documentação técnica em um único PDF.
Usa fpdf2 (já instalado no projeto).
"""
import os
import re
from fpdf import FPDF


class TechDocPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)
        self.section_number = 0
        self.subsection_number = 0

    def header(self):
        if self.page_no() == 1:
            return  # Capa personalizada
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, 'Eurokar - Documentação Técnica Completa', align='L')
        self.cell(0, 5, f'Página {self.page_no()}', align='R', new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(150, 150, 150)
        self.set_line_width(0.3)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(3)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 7)
        self.set_text_color(120, 120, 120)
        self.cell(0, 5, 'Documento interno - Eurokar Oficina Mecânica - IFSC Análise de Software', align='C')

    def add_cover(self):
        self.add_page()
        self.ln(40)
        self.set_font('Helvetica', 'B', 28)
        self.set_text_color(44, 62, 80)  # #2c3e50
        self.cell(0, 15, 'EUROKAR', align='C', new_x="LMARGIN", new_y="NEXT")
        self.ln(5)
        self.set_font('Helvetica', '', 16)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, 'Documentação Técnica Completa', align='C', new_x="LMARGIN", new_y="NEXT")
        self.ln(10)
        self.set_draw_color(44, 62, 80)
        self.set_line_width(1)
        self.line(50, self.get_y(), 160, self.get_y())
        self.ln(10)
        self.set_font('Helvetica', '', 12)
        self.set_text_color(60, 60, 60)
        self.cell(0, 8, 'Sistema Desktop para Gestão de Oficina Mecânica', align='C', new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 8, 'Python + Tkinter + SQLAlchemy + fpdf2', align='C', new_x="LMARGIN", new_y="NEXT")
        self.ln(15)
        self.set_font('Helvetica', 'I', 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 7, 'Parte 1: Visão Geral, Arquitetura e Camada de Dados', align='C', new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 7, 'Parte 2: Camada de Serviços e Interface (UI)', align='C', new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 7, 'Parte 3: Relatórios PDF, Testes, Fluxos e Dependências', align='C', new_x="LMARGIN", new_y="NEXT")
        self.ln(20)
        self.set_font('Helvetica', '', 10)
        self.set_text_color(80, 80, 80)
        self.cell(0, 7, 'Projeto Eurokar - IFSC Análise de Software (Av2 Marco 1)', align='C', new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 7, '2025', align='C', new_x="LMARGIN", new_y="NEXT")

    def add_toc(self):
        self.add_page()
        self.set_font('Helvetica', 'B', 18)
        self.set_text_color(44, 62, 80)
        self.cell(0, 12, 'Sumário', align='L', new_x="LMARGIN", new_y="NEXT")
        self.ln(5)
        self.set_draw_color(44, 62, 80)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(8)

        toc_entries = [
            ("1", "Visão Geral do Sistema", 3),
            ("2", "Arquitetura do Sistema", 4),
            ("3", "Camada de Banco de Dados (database/)", 6),
            ("4", "Camada de Models (models/)", 8),
            ("5", "Interações entre Models", 12),
            ("6", "Camada de Serviços (services/)", 14),
            ("7", "Camada de Interface - UI (ui/)", 18),
            ("8", "Padrões de UI Recorrentes", 23),
            ("9", "Camada de Relatórios (reports/)", 25),
            ("10", "Testes", 29),
            ("11", "Fluxos de Integração Completos", 31),
            ("12", "Mapeamento de Dependências", 33),
            ("13", "Resumo de Arquivos Principais", 35),
            ("14", "Como Executar", 36),
            ("15", "Pontos de Extensão Futura", 36),
        ]

        for num, title, _ in toc_entries:
            self.set_font('Helvetica', '', 11)
            self.set_text_color(50, 50, 50)
            self.cell(12, 7, num)
            self.cell(140, 7, title)
            self.cell(0, 7, '', new_x="LMARGIN", new_y="NEXT")

    def _sanitize_unicode(self, text):
        """Substitui caracteres Unicode por equivalentes ASCII."""
        replacements = {
            # Box drawing
            '├': '+', '└': '+', '│': '|', '─': '-', '┌': '+', '┐': '+',
            '┘': '+', '┴': '+', '┬': '+', '┤': '+', '┼': '+',
            # Arrows
            '►': '>', '◄': '<', '→': '->', '←': '<-', '↑': '^', '↓': 'v',
            '▼': 'v', '▲': '^', '▶': '>', '◀': '<',
            # Shapes
            '■': '#', '●': '*', '◆': '<>', '□': '[]', '○': '()',
            # Checkmarks
            '✓': '[x]', '✗': '[ ]', '☑': '[x]', '☐': '[ ]',
            # Math
            '×': 'x', '÷': '/', '±': '+/-', '≈': '~=', '≤': '<=', '≥': '>=',
            '≠': '!=', '∞': 'inf', '∑': 'sum', '∏': 'prod', '√': 'sqrt',
            '∫': 'int', '∂': 'd', 'Δ': 'Delta', 'π': 'pi',
            # Greek
            'α': 'alpha', 'β': 'beta', 'γ': 'gamma', 'δ': 'delta',
            'ε': 'epsilon', 'θ': 'theta', 'λ': 'lambda', 'μ': 'mu',
            'σ': 'sigma', 'φ': 'phi', 'ω': 'omega',
            # Sets
            'ℝ': 'R', 'ℤ': 'Z', 'ℕ': 'N', 'ℂ': 'C',
            # Brackets
            '⌈': 'ceil', '⌉': 'ceil', '⌊': 'floor', '⌋': 'floor',
            '⟨': '<', '⟩': '>', '«': '<<', '»': '>>',
            # Dots/dashes
            '•': '-', '·': '.', '…': '...', '—': '--', '–': '-',
            # Quotes
            ''': "'", ''': "'", '"': '"', '"': '"', '″': '"',
            '‹': '<', '›': '>',
            # Currency
            '€': 'EUR', '£': 'GBP', '¥': 'JPY',
            # Symbols
            '©': '(c)', '®': '(r)', '™': '(tm)', '°': 'deg',
            '§': 'sec', '¶': 'para', '†': '+', '‡': '++',
            '‣': '>', '⁃': '-', '⁌': '[', '⁍': ']',
            # Misc
            '№': 'No', '℗': '(p)', '℠': '(sm)', 'ℳ': 'M',
            '⅓': '1/3', '⅔': '2/3', '⅛': '1/8', '⅜': '3/8',
            '⅝': '5/8', '⅞': '7/8',
            # Portuguese accents
            'á': 'a', 'à': 'a', 'ã': 'a', 'â': 'a', 'ä': 'a',
            'é': 'e', 'è': 'e', 'ê': 'e', 'ë': 'e',
            'í': 'i', 'ì': 'i', 'î': 'i', 'ï': 'i',
            'ó': 'o', 'ò': 'o', 'õ': 'o', 'ô': 'o', 'ö': 'o',
            'ú': 'u', 'ù': 'u', 'û': 'u', 'ü': 'u',
            'ç': 'c', 'ñ': 'n',
            'Á': 'A', 'À': 'A', 'Ã': 'A', 'Â': 'A', 'Ä': 'A',
            'É': 'E', 'È': 'E', 'Ê': 'E', 'Ë': 'E',
            'Í': 'I', 'Ì': 'I', 'Î': 'I', 'Ï': 'I',
            'Ó': 'O', 'Ò': 'O', 'Õ': 'O', 'Ô': 'O', 'Ö': 'O',
            'Ú': 'U', 'Ù': 'U', 'Û': 'U', 'Ü': 'U',
            'Ç': 'C', 'Ñ': 'N',
            # Emojis
            '📦': '[BOX]', '⚠️': '[WARN]', '👥': '[USERS]', '🔧': '[TOOL]',
            '📋': '[CLIP]', '💰': '[MONEY]', '✅': '[OK]', '❌': '[ERR]',
            '➕': '[+]', '➖': '[-]', '🔍': '[SEARCH]', '📊': '[CHART]',
            '📄': '[DOC]', '🖨️': '[PRINT]', '📋': '[CLIP]', '🔄': '[SYNC]',
            '🚀': '[ROCKET]', '⭐': '[STAR]', '🐛': '[BUG]', '🔒': '[LOCK]',
            '🔑': '[KEY]', '📁': '[FOLDER]', '📝': '[NOTE]', '⏰': '[TIME]',
            '💾': '[SAVE]', '🗑️': '[TRASH]', '✏️': '[EDIT]', '👁️': '[VIEW]',
            '📧': '[MAIL]', '📞': '[PHONE]', '🏠': '[HOME]', '🚗': '[CAR]',
            '🔴': '[RED]', '🟢': '[GREEN]', '🟡': '[YELLOW]', '🔵': '[BLUE]',
        }
        for unicode_char, ascii_char in replacements.items():
            text = text.replace(unicode_char, ascii_char)
        return text

    def write_markdown(self, md_text):
        """Processa texto markdown simplificado e escreve no PDF."""
        # Sanitiza caracteres Unicode problemáticos
        md_text = self._sanitize_unicode(md_text)
        lines = md_text.split('\n')
        i = 0
        in_code_block = False
        code_block_lines = []
        code_lang = ''

        while i < len(lines):
            line = lines[i]
            stripped = line.strip()

            # Bloco de código
            if stripped.startswith('```'):
                if not in_code_block:
                    in_code_block = True
                    code_lang = stripped[3:].strip()
                    code_block_lines = []
                else:
                    in_code_block = False
                    self._write_code_block(code_block_lines, code_lang)
                i += 1
                continue

            if in_code_block:
                code_block_lines.append(line)
                i += 1
                continue

            # Cabeçalhos
            if stripped.startswith('# '):
                self._add_h1(stripped[2:].strip())
            elif stripped.startswith('## '):
                self._add_h2(stripped[3:].strip())
            elif stripped.startswith('### '):
                self._add_h3(stripped[4:].strip())
            elif stripped.startswith('#### '):
                self._add_h4(stripped[5:].strip())
            # Tabela
            elif stripped.startswith('|') and '|' in stripped[1:]:
                table_lines = []
                while i < len(lines) and lines[i].strip().startswith('|'):
                    table_lines.append(lines[i].strip())
                    i += 1
                self._write_table(table_lines)
                continue
            # Linha horizontal
            elif stripped in ('---', '***'):
                self._horizontal_rule()
            # Lista com checkbox
            elif stripped.startswith('- [ ]') or stripped.startswith('- [x]') or stripped.startswith('- [X]'):
                self._write_bullet(stripped[5:].strip(), checked=stripped[3] in 'xX')
            # Lista não ordenada
            elif stripped.startswith('- ') or stripped.startswith('* '):
                self._write_bullet(stripped[2:].strip())
            # Lista ordenada
            elif re.match(r'^\d+\.\s', stripped):
                self._write_numbered(stripped)
            # Citação
            elif stripped.startswith('> '):
                self._write_quote(stripped[2:].strip())
            # Parágrafo vazio
            elif not stripped:
                self.ln(3)
            # Texto normal
            else:
                self._write_paragraph(line)

            i += 1

        # Fecha bloco de código se aberto no final
        if in_code_block and code_block_lines:
            self._write_code_block(code_block_lines, code_lang)

    def _add_h1(self, text):
        self.ln(4)
        self.set_font('Helvetica', 'B', 18)
        self.set_text_color(44, 62, 80)
        self.cell(0, 10, text, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(44, 62, 80)
        self.set_line_width(0.8)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)
        self.section_number += 1
        self.subsection_number = 0

    def _add_h2(self, text):
        self.ln(3)
        self.subsection_number += 1
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(52, 152, 219)  # #3498db
        self.cell(0, 8, f'{self.section_number}.{self.subsection_number} {text}', new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(52, 152, 219)
        self.set_line_width(0.4)
        self.line(10, self.get_y(), 120, self.get_y())
        self.ln(4)

    def _add_h3(self, text):
        self.ln(2)
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(44, 62, 80)
        self.cell(0, 7, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def _add_h4(self, text):
        self.ln(1)
        self.set_font('Helvetica', 'BI', 10)
        self.set_text_color(80, 80, 80)
        self.cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def _write_paragraph(self, text):
        # Processa formatação inline: **bold**, *italic*, `code`
        self.set_font('Helvetica', '', 10)
        self.set_text_color(50, 50, 50)
        self._write_formatted_text(text)
        self.ln(5)

    def _write_formatted_text(self, text):
        """Escreve texto com formatação markdown inline simples."""
        # Divide por **bold**, *italic*, `code`
        parts = re.split(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)', text)
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                self.set_font('Helvetica', 'B', 10)
                self.write(5, part[2:-2])
                self.set_font('Helvetica', '', 10)
            elif part.startswith('*') and part.endswith('*'):
                self.set_font('Helvetica', 'I', 10)
                self.write(5, part[1:-1])
                self.set_font('Helvetica', '', 10)
            elif part.startswith('`') and part.endswith('`'):
                self.set_font('Courier', '', 9)
                self.set_text_color(180, 50, 50)
                self.write(5, part[1:-1])
                self.set_text_color(50, 50, 50)
                self.set_font('Helvetica', '', 10)
            else:
                self.write(5, part)

    def _write_bullet(self, text, checked=False):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(50, 50, 50)
        x = self.get_x()
        self.set_x(x + 5)
        if checked:
            self.cell(5, 5, '[x]')
        else:
            self.cell(5, 5, '[-]')
        self._write_formatted_text(text)
        self.ln(4)

    def _write_numbered(self, text):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(50, 50, 50)
        self.set_x(self.get_x() + 5)
        self._write_formatted_text(text)
        self.ln(4)

    def _write_quote(self, text):
        self.set_font('Helvetica', 'I', 9)
        self.set_text_color(100, 100, 100)
        x = self.get_x()
        self.set_x(x + 5)
        self.set_draw_color(52, 152, 219)
        self.set_line_width(2)
        y = self.get_y()
        self.line(x + 5, y, x + 7, y + 5)
        self.set_x(x + 10)
        self.multi_cell(170, 5, text)
        self.ln(3)

    def _horizontal_rule(self):
        self.ln(2)
        self.set_draw_color(150, 150, 150)
        self.set_line_width(0.3)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def _write_code_block(self, lines, lang=''):
        self.ln(2)
        self.set_fill_color(240, 240, 240)
        self.set_font('Courier', '', 8)
        self.set_text_color(50, 50, 50)

        # Label da linguagem
        if lang:
            self.set_font('Courier', 'B', 8)
            self.set_text_color(100, 100, 100)
            self.cell(0, 5, f' {lang} ', fill=True, new_x="LMARGIN", new_y="NEXT")
            self.set_font('Courier', '', 8)
            self.set_text_color(50, 50, 50)

        for line in lines:
            # Trunca linhas muito longas
            if len(line) > 110:
                line = line[:107] + '...'
            self.cell(0, 4.5, ' ' + line, fill=True, new_x="LMARGIN", new_y="NEXT")

        self.ln(4)

    def _write_table(self, lines):
        """Renderiza tabela markdown simples."""
        if len(lines) < 2:
            return

        self.ln(2)

        # Parse headers
        headers = [c.strip() for c in lines[0].split('|') if c.strip()]
        # Skip separator line
        data_rows = []
        for line in lines[2:]:
            cells = [c.strip() for c in line.split('|') if c.strip()]
            if cells:
                data_rows.append(cells)

        if not headers:
            return

        # Calcula larguras
        col_count = len(headers)
        available_width = 180
        col_width = available_width / col_count

        # Header
        self.set_font('Helvetica', 'B', 8)
        self.set_fill_color(44, 62, 80)
        self.set_text_color(255, 255, 255)
        for h in headers:
            self.cell(col_width, 6, h[:20], border=1, align='C', fill=True)
        self.ln()

        # Data rows
        self.set_font('Helvetica', '', 7.5)
        self.set_text_color(50, 50, 50)
        fill = False
        for row in data_rows:
            if self.get_y() > 260:
                self.add_page()
                # Repete header
                self.set_font('Helvetica', 'B', 8)
                self.set_fill_color(44, 62, 80)
                self.set_text_color(255, 255, 255)
                for h in headers:
                    self.cell(col_width, 6, h[:20], border=1, align='C', fill=True)
                self.ln()
                self.set_font('Helvetica', '', 7.5)
                self.set_text_color(50, 50, 50)

            self.set_fill_color(245, 245, 245) if fill else self.set_fill_color(255, 255, 255)
            for cell in row:
                text = cell[:22]
                self.cell(col_width, 5.5, text, border=1, align='L', fill=True)
            self.ln()
            fill = not fill

        self.ln(4)


def main():
    base_dir = r'C:\Users\vinik\eurokar_demo'
    files = [
        'DOCUMENTACAO_TECNICA_PARTE1.md',
        'DOCUMENTACAO_TECNICA_PARTE2.md',
        'DOCUMENTACAO_TECNICA_PARTE3.md',
    ]

    pdf = TechDocPDF()
    pdf.add_cover()
    pdf.add_toc()

    for fname in files:
        fpath = os.path.join(base_dir, fname)
        if os.path.exists(fpath):
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            print(f'Processing {fname} ({len(content)} chars)...')
            pdf.write_markdown(content)
            print(f'  -> Now at page {pdf.page_no()}')
        else:
            print(f'Arquivo não encontrado: {fpath}')

    output_path = os.path.join(base_dir, 'Documentacao_Tecnica_Eurokar_Completa.pdf')
    pdf.output(output_path)
    print(f'PDF gerado com sucesso: {output_path}')
    print(f'Total de páginas: {pdf.page_no()}')


if __name__ == '__main__':
    main()