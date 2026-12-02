# Eurokar - Sistema de Gestão de Estoque e Controle de Notas

Sistema desktop para oficina mecânica desenvolvido em Python com Tkinter, SQLite e SQLAlchemy.

##  Funcionalidades

- **Gestão de Estoque**: Cadastro de peças, controle de entrada/saída, alertas de estoque baixo, histórico de movimentações
- **Cadastro de Clientes**: Dados pessoais e do veículo
- **Atendimentos/Serviços**: Registro completo com peças, mão de obra, cálculo automático de totais
- **Recibos/Orçamentos**: Geração de PDF profissional (documento não fiscal)
- **Relatórios**: Peças mais utilizadas, histórico de estoque

##  Como Executar

### Pré-requisitos
- Python 3.8+
- pip

### Instalação

```bash
# Clone/entre no diretório do projeto
cd eurokar_demo

# Instale as dependências
pip install -r requirements.txt

# Execute o sistema
python main.py
```

### Dependências
- `sqlalchemy>=2.0.0` - ORM para banco de dados
- `fpdf2>=2.7.0` - Geração de PDF

##  Telas do Sistema

1. **Dashboard/Início** - Visão geral com cards de estatísticas e ações rápidas
2. **Estoque de Peças** - Listagem, busca, cadastro, entrada/saída, histórico, alertas
3. **Clientes** - Cadastro completo com dados do veículo
4. **Novo Atendimento** - Formulário com abas: Dados, Peças, Valores (cálculo automático)
5. **Atendimentos** - Lista com filtros por status, edição, recibo
6. **Recibos** - Pré-visualização e geração de PDF

##  Banco de Dados

O banco SQLite é criado automaticamente em `database/eurokar.db` na primeira execução.

### Entidades Principais
- **Cliente** - Dados pessoais + veículo
- **Peça** - Código, nome, estoque, mínimo, preço
- **Atendimento** - Vinculado a cliente, status, valores
- **AtendimentoPeça** - Associativa (qtd, preço no momento)
- **MovimentoEstoque** - Histórico de entradas/saídas/ajustes

##  Geração de Recibo

O recibo é gerado em PDF e inclui:
- Cabeçalho da oficina
- Dados do atendimento (número, data, status)
- Dados do cliente e veículo
- Descrição do serviço
- Tabela de peças utilizadas (código, descrição, qtd, valor unitário, subtotal)
- Resumo financeiro (mão de obra, peças, total)
- Observações
- Rodapé informativo (documento não fiscal)
