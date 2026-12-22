# CLAUDE.md - Diretrizes de Engenharia do Projeto

## Visão Geral
Este projeto é um **Agente de Integração Legada para Forward Deployed Engineers (FDE)**. Ele inspeciona bancos de dados SQL legados, valida contratos de API em JSON, sugere mapeamentos de ETL e gera um relatório técnico de onboarding para clientes.

## Stack Tecnológica
- **Linguagem:** Python 3.11+
- **API & Web:** FastAPI, Uvicorn, Pydantic v2
- **IA & Fallback:** SDK `google-genai` (modelo `gemini-2.5-flash`) com Structured Outputs + fallback determinístico offline
- **Banco de Dados:** SQLite (simulando sistemas legados)
- **Testes:** Pytest

## Regras de Arquitetura
1. **Motor LLM Agnóstico (Gemini + Fallback):** Utilizar o SDK `google-genai` com *Structured Outputs* (Pydantic) quando `GEMINI_API_KEY` estiver presente no `.env`. Caso não haja chave configurada (ex: ambiente de CI/CD ou teste offline), acionar automaticamente o fallback determinístico em Python puro.
2. **Tipagem Estrita:** Todas as entradas e saídas de dados devem usar modelos Pydantic.
3. **Padrão MCP (Model Context Protocol):** Expor as funções de inspeção de banco e validação de contrato em um formato de manifesto JSON compatível com ferramentas de agentes.
4. **Código Limpo:** Funções pequenas, docstrings claras em português e tratamento explícito de erros.

## Comandos Úteis
- Gerar banco legado: `python data/seed_legacy_db.py`
- Rodar API: `uvicorn app.main:app --reload`
- Rodar Testes: `pytest`
