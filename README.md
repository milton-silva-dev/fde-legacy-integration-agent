# FDE Legacy Integration Agent

[English](#english) | [Português](#portugues)

## Portugues

O **FDE Legacy Integration Agent** inspeciona bancos legados, identifica o formato de tabelas e colunas confusas e sugere um schema moderno para onboarding de integrações. O projeto foi criado para engenheiros de implantação (`Forward Deployed Engineers`) que precisam compreender sistemas industriais e comerciais antigos rapidamente.

### Arquitetura

```text
FastAPI
  ├── GET /health             Estado da API e do motor de mapeamento
  ├── GET /mcp/tools          Manifesto MCP para agentes externos
  └── POST /analyze-legacy-db Inspeção + mapeamento + relatório
          │
          ├── inspector.py     SQLite, tabelas, colunas, tipos e amostras
          │
          └── llm_mapper.py
               ├── Gemini 2.5 Flash (Structured Outputs/Pydantic)
               └── fallback determinístico offline
```

### Padrão MCP

O endpoint `/mcp/tools` publica um manifesto compatível com ferramentas de agentes externos. Ele informa o servidor, os nomes das ferramentas e seus esquemas de entrada e saída. O aplicativo não exige que agentes externos implementem prompts proprietários: eles podem descobrir as capacidades por meio desse manifesto.

### Fallback determinístico

Sem `GEMINI_API_KEY`, o projeto usa automaticamente regras locais em [app/inspector.py](app/inspector.py). Também muda para esse modo quando ocorre qualquer erro na API Gemini, mantendo o resultado disponível em ambientes CI/CD, offline ou temporariamente sem conectividade.

Os mapeamentos incluem:

- Nome original da coluna
- Destino moderno sugerido
- Score de confiança de 0 a 100
- Tipo de dado legado
- Alertas de conversão e integridade

### Banco legado

[data/seed_legacy_db.py](data/seed_legacy_db.py) cria [data/legacy_erp.db](data/legacy_erp.db) com quatro tabelas simulando clientes, notas fiscais, materiais e ordens de produção. São gerados 20 registros por tabela.

Exemplos de nomes legados:

- `tb_cli_01`
- `vl_tot_nf`
- `dt_emis_doc`
- `cod_mat_erp`
- `st_ord_prod`

### Instalação

Requisitos: Python 3.11 ou superior.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Crie um arquivo `.env` opcional na raiz:

```dotenv
GEMINI_API_KEY=sua_chave_aqui
```

### Execução

Gerar ou recriar o banco:

```powershell
python data\seed_legacy_db.py
```

Iniciar a API:

```powershell
uvicorn app.main:app --reload
```

URLs úteis:

- Health: http://127.0.0.1:8000/health
- Manifesto MCP: http://127.0.0.1:8000/mcp/tools
- Documentação Swagger: http://127.0.0.1:8000/docs
- Análise: `POST http://127.0.0.1:8000/analyze-legacy-db`

Exemplo:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/analyze-legacy-db
```

### Testes

```powershell
.\.venv\Scripts\python.exe -m pytest
```

### Estrutura

```text
app/
  main.py
  inspector.py
  llm_mapper.py
  schemas.py
data/
  seed_legacy_db.py
  legacy_erp.db
tests/
README.md
requirements.txt
```

---

## English

The **FDE Legacy Integration Agent** inspects legacy databases, identifies confusing table and column formats, and proposes a modern schema for integration onboarding. It is intended for Forward Deployed Engineers who need to understand legacy industrial and commercial systems quickly.

### Architecture

```text
FastAPI
  ├── GET /health             API and mapping-engine status
  ├── GET /mcp/tools          MCP manifest for external agents
  └── POST /analyze-legacy-db Inspection + mapping + onboarding report
          │
          ├── inspector.py     SQLite, tables, columns, types and samples
          │
          └── llm_mapper.py
               ├── Gemini 2.5 Flash (Pydantic Structured Outputs)
               └── Deterministic offline fallback
```

### MCP Pattern

The `/mcp/tools` endpoint publishes a tool manifest for external agents. It describes the server, tool names, and input/output schemas so agents can discover capabilities without proprietary prompt integration.

### Deterministic Fallback

Without `GEMINI_API_KEY`, the project automatically uses local rules from [app/inspector.py](app/inspector.py). It also switches to fallback mode when the Gemini API raises an error, keeping analysis available in CI/CD, offline, or temporarily disconnected environments.

Mappings include the original column name, suggested modern destination, confidence score, legacy data type, and conversion or integrity alerts.

### Setup

Requirements: Python 3.11 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Optionally create `.env` in the project root:

```dotenv
GEMINI_API_KEY=your_key_here
```

### Run

```powershell
python data\seed_legacy_db.py
uvicorn app.main:app --reload
.\.venv\Scripts\python.exe -m pytest
```
