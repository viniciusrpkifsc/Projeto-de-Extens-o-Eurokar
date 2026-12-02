# Eurokar - Sistema de Gestão de Estoque e Controle de Notas

> Sistema desktop para oficina mecânica desenvolvido em Python com **Tkinter**, **SQLite** e **SQLAlchemy**.

---

##  Visão Geral

O **Eurokar** é um sistema de gestão completo para oficinas mecânicas, desenvolvido como projeto acadêmico (IFSC - Análise de Software, Av2 Marco 1). O sistema permite gerenciar estoque de peças, cadastro de clientes com veículos, atendimentos/serviços com cálculo automático de valores, e geração de recibos/orçamentos em PDF.

---

##  Stack Tecnológico

| Categoria | Tecnologia | Versão | Finalidade |
|-----------|------------|--------|------------|
| **Linguagem** | Python | 3.8+ | Linguagem principal |
| **Interface Gráfica** | Tkinter (ttk) | Nativo | GUI desktop nativa |
| **Banco de Dados** | SQLite | Nativo | Armazenamento local (arquivo único) |
| **ORM** | SQLAlchemy | ≥ 2.0.0 | Mapeamento objeto-relacional |
| **Geração de PDF** | fpdf2 | ≥ 2.7.0 | Criação de recibos profissionais |

---

##  Arquitetura do Projeto

```
eurokar_demo/
├── main.py                 # Ponto de entrada da aplicação
├── requirements.txt        # Dependências do projeto
├── database/               # Camada de persistência
│   ├── db.py              # Configuração do banco (SQLAlchemy + SQLite)
│   └── __init__.py
├── models/                # Entidades do domínio (Models)
│   ├── cliente.py         # Cliente + dados do veículo
│   ├── peca.py            # Peça com controle de estoque
│   ├── atendimento.py     # Atendimento + peças associadas
│   ├── movimento_estoque.py # Histórico de movimentações
│   └── __init__.py
├── services/              # Regras de negócio (Services)
│   ├── estoque_service.py # Operações de estoque
│   ├── atendimento_service.py # Operações de atendimentos/clientes
│   └── __init__.py
├── ui/                    # Interface gráfica (Tkinter)
│   ├── main_window.py     # Janela principal com menu lateral
│   ├── estoque_screen.py  # Tela de gestão de estoque
│   ├── cliente_screen.py  # Tela de cadastro de clientes
│   ├── atendimento_screen.py # Tela de atendimentos (lista + formulário)
│   ├── recibo_screen.py   # Tela de pré-visualização e geração de PDF
│   └── __init__.py
├── reports/               # Geração de relatórios
│   ├── recibo_pdf.py      # PDF profissional com fpdf2
│   └── __init__.py
├── test_10_entries.py     # Teste com 10 entradas
└── test_completo.py       # Testes completos do sistema
```

---

##  Banco de Dados

### Localização
- Arquivo: `database/eurokar.db` (criado automaticamente na primeira execução)
- Engine: SQLite com SQLAlchemy 2.0+

### Entidades Principais

#### 1. **Cliente** (`clientes`)
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | PK, auto-incremento |
| nome | String(100) | Nome completo (obrigatório) |
| telefone | String(20) | Telefone de contato |
| email | String(100) | E-mail |
| endereco | String(200) | Endereço completo |
| veiculo_marca | String(50) | Marca do veículo |
| veiculo_modelo | String(50) | Modelo do veículo |
| veiculo_ano | Integer | Ano do veículo |
| veiculo_placa | String(10) | Placa (única) |
| veiculo_cor | String(30) | Cor do veículo |
| created_at | DateTime | Data de cadastro |
| updated_at | DateTime | Última atualização |

**Relacionamento**: 1:N com `Atendimento`

---

#### 2. **Peça** (`pecas`)
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | PK, auto-incremento |
| codigo | String(20) | Código único (ex: FLT-001) |
| nome | String(100) | Nome da peça (obrigatório) |
| descricao | String(255) | Descrição detalhada |
| quantidade_estoque | Integer | Estoque atual (default: 0) |
| quantidade_minima | Integer | Estoque mínimo para alerta (default: 5) |
| preco_unitario | Float | Preço de venda (default: 0.0) |
| unidade | String(10) | Unidade: UN, KG, M, etc. (default: UN) |
| created_at | DateTime | Data de cadastro |
| updated_at | DateTime | Última atualização |

**Propriedade computada**: `estoque_baixo` → `quantidade_estoque <= quantidade_minima`

**Relacionamentos**:
- 1:N com `AtendimentoPeca` (peças usadas em atendimentos)
- 1:N com `MovimentoEstoque` (histórico de movimentações)

---

#### 3. **Atendimento** (`atendimentos`)
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | PK, auto-incremento |
| cliente_id | Integer | FK → Cliente (obrigatório) |
| status | Enum | ABERTO, EM_ANDAMENTO, CONCLUIDO, CANCELADO |
| descricao | String(500) | Descrição do serviço/defeito |
| valor_mao_obra | Float | Valor da mão de obra (default: 0.0) |
| valor_total | Float | Total (mão de obra + peças) |
| observacoes | String(500) | Observações gerais |
| created_at | DateTime | Data de abertura |
| updated_at | DateTime | Última atualização |
| concluido_at | DateTime | Data de conclusão (nullable) |

**Relacionamentos**:
- N:1 com `Cliente`
- 1:N com `AtendimentoPeca` (peças utilizadas)

---

#### 4. **AtendimentoPeca** (`atendimento_pecas`) - Tabela Associativa
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | PK |
| atendimento_id | Integer | FK → Atendimento |
| peca_id | Integer | FK → Peça |
| quantidade | Integer | Quantidade utilizada |
| preco_unitario_momento | Float | Preço no momento do uso (histórico) |
| subtotal | Float | quantidade × preco_unitario_momento |

---

#### 5. **MovimentoEstoque** (`movimentos_estoque`)
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | PK |
| peca_id | Integer | FK → Peça |
| tipo | Enum | ENTRADA, SAIDA, AJUSTE |
| quantidade | Integer | Quantidade movimentada |
| quantidade_anterior | Integer | Estoque antes da movimentação |
| quantidade_posterior | Integer | Estoque após a movimentação |
| motivo | String(100) | Motivo: "Compra", "Venda", "Atendimento #123", etc. |
| referencia_id | Integer | ID do atendimento (se aplicável) |
| created_at | DateTime | Data/hora da movimentação |

**Finalidade**: Auditoria completa e relatórios de movimentação

---

##  Módulos e Funcionalidades

### 1. **Estoque de Peças** (`services/estoque_service.py`, `ui/estoque_screen.py`)

**Funcionalidades**:
-  Cadastro de peças (código único, nome, preço, unidade, estoque mínimo)
-  Listagem com busca por código/nome e filtro "apenas estoque baixo"
-  **Entrada no estoque** (compra/reposição) com registro de movimento
-  **Saída do estoque** (venda/uso interno) com validação de disponibilidade
-  **Ajuste manual** de estoque (inventário) com registro de diferença
-  **Histórico completo** de movimentações por peça (com data, tipo, quantidades, motivo)
-  **Alertas visuais**:  OK |  BAIXO |  ZERADO
-  **Relatório de peças mais usadas** (ranking por saídas)
-  Exclusão com validação (não permite excluir se houver histórico)

**Regras de Negócio**:
- Código de peça deve ser único (case-insensitive, armazenado em maiúsculas)
- Estoque nunca pode ficar negativo
- Toda movimentação gera registro em `MovimentoEstoque` para auditoria
- Cadastro inicial com estoque > 0 gera movimento de ENTRADA automático

---

### 2. **Cadastro de Clientes** (`services/atendimento_service.py`, `ui/cliente_screen.py`)

**Funcionalidades**:
-  Cadastro completo: dados pessoais + dados do veículo
-  Listagem com busca por nome, placa ou telefone
-  Edição de dados
-  Visualização de atendimentos do cliente
-  Exclusão com validação (não permite se houver atendimentos vinculados)

**Campos do Veículo**:
- Marca, Modelo, Ano, Placa (única), Cor

---

### 3. **Atendimentos/Serviços** (`services/atendimento_service.py`, `ui/atendimento_screen.py`)

**Funcionalidades**:
-  **Modo Lista**: Visualização com filtros por status
-  **Modo Formulário** (abas):
  - ** Dados**: Cliente (combo), descrição do serviço, mão de obra, observações
  - ** Peças**: Adicionar/remover/editar quantidade de peças (busca com estoque disponível)
  - ** Valores**: Resumo financeiro em tempo real (mão de obra + peças = total)
-  **Cálculo automático** de totais ao adicionar/remover peças ou alterar mão de obra
-  **Conclusão de atendimento**: Baixa automática no estoque das peças utilizadas
-  **Cancelamento** (apenas se não concluído)
-  Validações: estoque suficiente, não alterar atendimento concluído/cancelado

**Status do Atendimento**:
| Status | Cor | Descrição |
|--------|-----|-----------|
| ABERTO |  Azul | Recém-criado, aguardando início |
| EM_ANDAMENTO |  Amarelo | Em execução |
| CONCLUIDO |  Verde | Finalizado, estoque baixado |
| CANCELADO |  Vermelho | Cancelado sem baixa no estoque |

---

### 4. **Recibos/Orçamentos** (`reports/recibo_pdf.py`, `ui/recibo_screen.py`)

**Funcionalidades**:
-  **Pré-visualização** formatada na tela (text widget com cores/tags)
-  **Geração de PDF profissional** com `fpdf2`
-  **Salvar como PDF** via dialog nativo do SO
-  **Copiar texto** para área de transferência

**Conteúdo do Recibo PDF**:
```
┌─────────────────────────────────────────────────────────┐
│                    EUROKAR                                │
│                 Oficina Mecânica                          │
│    Recibo de Serviço / Orçamento (Documento Não Fiscal)  │
├─────────────────────────────────────────────────────────┤
│  DADOS DO ATENDIMENTO                                    │
│  Nº Atendimento: #123    Data: 15/01/2025 14:30         │
│  Status: CONCLUIDO                                        │
├─────────────────────────────────────────────────────────┤
│  DADOS DO CLIENTE                                        │
│  Nome: João Silva    Telefone: (48) 99999-9999          │
│  E-mail: joao@email.com                                   │
├─────────────────────────────────────────────────────────┤
│  DADOS DO VEÍCULO                                        │
│  Fiat Uno (2018) - Branco - Placa: ABC-1234              │
├─────────────────────────────────────────────────────────┤
│  DESCRIÇÃO DO SERVIÇO                                    │
│  Troca de óleo e filtros, revisão de freios              │
├─────────────────────────────────────────────────────────┤
│  PEÇAS UTILIZADAS                                        │
│  ┌────┬──────────┬──────────────┬────┬──────────┬───────┐│
│  │Item│ Código   │ Descrição    │ Qtd│ Vl.Unit. │Subtot.││
│  ├────┼──────────┼──────────────┼────┼──────────┼───────┤│
│  │ 1  │ FLT-001  │ Filtro Óleo  │  1 │ R$ 45,00 │ 45,00 ││
│  │ 2  │ OLE-005  │ Óleo 5W30 1L │  4 │ R$ 35,00 │ 140,00││
│  └────┴──────────┴──────────────┴────┴──────────┴───────┘│
│  Total Peças: R$ 185,00                                    │
├─────────────────────────────────────────────────────────┤
│  VALORES                                                 │
│  Mão de Obra:    R$ 120,00                               │
│  Peças:          R$ 185,00                               │
│  ─────────────────────────                               │
│  TOTAL:          R$ 305,00                               │
├─────────────────────────────────────────────────────────┤
│  Observações: Cliente retorna em 6 meses                 │
├─────────────────────────────────────────────────────────┤
│  Este é um recibo de serviço / orçamento.                │
│  Não possui validade fiscal (não é nota fiscal).         │
│  Emitido em 15/01/2025 às 14:35                          │
│  Eurokar Oficina Mecânica - Obrigado pela preferência!   │
└─────────────────────────────────────────────────────────┘
```

---

### 5. **Dashboard / Tela Inicial** (`ui/main_window.py`)

**Cards de Estatísticas**:
-  **Peças Cadastradas** (azul)
-  **Estoque Baixo** (vermelho se > 0, verde se 0)
-  **Clientes Cadastrados** (verde)
-  **Atendimentos Abertos** (laranja)

**Ações Rápidas**:
-  Cadastrar Peça → abre tela de Estoque
-  Novo Cliente → abre tela de Clientes

**Barra de Status**:
- Mensagens de feedback das operações
- Relógio em tempo real (dd/mm/aaaa HH:MM:SS)

---

##  Fluxos Principais

### Fluxo: Novo Atendimento Completo
```
1. Usuário clica em "Atendimentos" → "Novo Atendimento"
2. Preenche aba DADOS:
   - Seleciona cliente (carrega veículo automaticamente)
   - Descreve o serviço/defeito
   - Define valor da mão de obra
3. Vai na aba PEÇAS:
   - Clica "Adicionar Peça"
   - Busca peça (mostra estoque disponível)
   - Define quantidade (valida estoque)
   - Total atualiza automaticamente
4. Confere aba VALORES (resumo)
5. Clica "Salvar" → cria atendimento com status ABERTO
6. Quando serviço finalizado: clica "Concluir"
   - Sistema valida estoque para todas as peças
   - Baixa automaticamente no estoque (movimento SAÍDA)
   - Muda status para CONCLUIDO
   - Registra data/hora de conclusão
7. Gera recibo: botão "Recibo" → pré-visualização → PDF
```

### Fluxo: Reposição de Estoque
```
1. Usuário vai em "Estoque de Peças"
2. Localiza peça (busca ou filtro "estoque baixo")
3. Clica " Entrada"
4. Informa quantidade e motivo (ex: "Compra nota fiscal #456")
5. Sistema:
   - Atualiza quantidade_estoque
   - Cria MovimentoEstoque (ENTRADA, qtd_anterior, qtd_posterior)
   - Atualiza card "Estoque Baixo" no dashboard
```

---

##  Interface do Usuário (UI/UX)

### Tecnologias
- **Tkinter/ttk**: Toolkit nativo do Python
- **Tema**: `clam` (visual moderno, consistente cross-platform)
- **Fonte**: Segoe UI (Windows) / fallback automático
- **Cores**: Paleta profissional (#2c3e50, #3498db, #27ae60, #e74c3c, #f39c12)

### Componentes Principais
| Componente | Widget | Estilo |
|------------|--------|--------|
| Janela Principal | `tk.Tk` | 1024x700, redimensionável |
| Menu Lateral | `ttk.Frame` + `ttk.Button` | Largura fixa 220px, cards |
| Área de Conteúdo | `ttk.Frame` | Expansível, troca dinâmica de telas |
| Tabelas | `ttk.Treeview` | Ordenação, scroll, tags de cor |
| Formulários | `ttk.Entry`, `ttk.Combobox`, `ttk.Spinbox`, `tk.Text` | Validação em tempo real |
| Diálogos | `tk.Toplevel` | Modal, centralizado na janela pai |
| Statusbar | `ttk.Frame` | Mensagem + relógio |

### Padrões de UI
- **Menu lateral fixo** com navegação por botões
- **Troca de telas** via limpeza do `content_frame` + instância da nova screen
- **Treeviews** com colunas redimensionáveis, ordenação, seleção única/múltipla
- **Menus de contexto** (botão direito) nas tabelas
- **Validação visual**: cores de fundo nas linhas (estoque baixo, status de atendimento)
- **Feedback imediato**: messagebox (sucesso/erro/aviso) + statusbar

---

##  Serviços (Camada de Negócio)

### EstoqueService (`services/estoque_service.py`)
```python
class EstoqueService:
    # CRUD
    listar_todas(apenas_baixo=False, busca="")
    buscar_por_id(id)
    buscar_por_codigo(codigo)
    criar(codigo, nome, qtd_estoque, qtd_minima, preco, descricao, unidade)
    atualizar(id, **kwargs)
    excluir(id)

    # Movimentações
    entrada(peca_id, quantidade, motivo, referencia_id)
    saida(peca_id, quantidade, motivo, referencia_id)
    ajustar(peca_id, nova_qtd, motivo)

    # Consultas/Relatórios
    get_historico(peca_id, limite=50)
    get_pecas_mais_usadas(limite=10)
    get_alertas_estoque_baixo()
```

### AtendimentoService (`services/atendimento_service.py`)
```python
class AtendimentoService:
    # Clientes
    listar_clientes(busca="")
    buscar_cliente_por_id(id)
    criar_cliente(nome, telefone, email, endereco, veiculo_*)
    atualizar_cliente(id, **kwargs)

    # Atendimentos
    listar_atendimentos(status=None, cliente_id=None)
    buscar_atendimento_por_id(id)
    criar_atendimento(cliente_id, descricao, valor_mao_obra)
    adicionar_peca(atendimento_id, peca_id, quantidade)
    remover_peca(atendimento_id, peca_id)
    atualizar_mao_obra(atendimento_id, valor)
    concluir_atendimento(atendimento_id, observacoes)
    cancelar_atendimento(atendimento_id)
    get_dados_recibo(atendimento_id)  # Retorna dict completo para PDF
```

---

##  Relatórios Disponíveis

| Relatório | Local | Descrição |
|-----------|-------|-----------|
| **Recibo/Orçamento PDF** | `reports/recibo_pdf.py` | Documento profissional completo |
| **Pré-visualização Recibo** | `ui/recibo_screen.py` | Visualização na tela antes de gerar PDF |
| **Histórico de Peça** | `ui/estoque_screen.py` → "Histórico" | Movimentações de uma peça específica |
| **Peças Mais Usadas** | `ui/estoque_screen.py` → "Mais Usadas" | Ranking por quantidade de saídas |
| **Atendimentos por Cliente** | `ui/cliente_screen.py` → "Atendimentos" | Lista de serviços de um cliente |
| **Dashboard** | `ui/main_window.py` | Cards de estatísticas em tempo real |

---

##  Como Executar

### Pré-requisitos
- Python 3.8 ou superior
- pip (gerenciador de pacotes)

### Instalação e Execução
```bash
# 1. Entre no diretório do projeto
cd eurokar_demo

# 2. (Opcional) Crie ambiente virtual
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute o sistema
python main.py
```

### Dependências (requirements.txt)
```
sqlalchemy>=2.0.0
fpdf2>=2.7.0
```

---

##  Testes

### Arquivos de Teste
- **`test_10_entries.py`**: Popula o banco com 10 entradas de exemplo (clientes, peças, atendimentos)
- **`test_completo.py`**: Testes automatizados das regras de negócio (services, models)

### Executar Testes
```bash
python test_10_entries.py   # Cria dados de exemplo
python test_completo.py     # Executa suíte de testes
```

---

##  Licença e Contexto

- **Projeto**: Acadêmico - IFSC Análise e Desenvolvimento de Sistemas
- **Status**: Funcional, pronto para uso e demonstração


---

##  Arquivos Principais para Estudo

| Arquivo | O que ensina |
|---------|--------------|
| `main.py` | Inicialização, bootstrap da aplicação |
| `database/db.py` | Configuração SQLAlchemy + SQLite |
| `models/*.py` | Definição de entidades, relacionamentos, enums, properties |
| `services/*.py` | Padrão Service Layer, transações, regras de negócio |
| `ui/main_window.py` | Arquitetura de janela principal + troca de telas |
| `ui/*_screen.py` | Telas com Treeview, formulários, diálogos, validação |
| `reports/recibo_pdf.py` | Geração de PDF profissional com fpdf2 |

---

*Documentação gerada em 2025 - Projeto Eurokar v1.0.0*