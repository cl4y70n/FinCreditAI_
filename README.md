# FinCreditAI

FinCreditAI — Assistente Virtual Inteligente de Análise de Crédito e Previsão Financeira

Projeto em Python para rodar no VS Code, integrado ao Telegram e Gemini (Google). Inclui Docker e suporte a DB persistente (SQLite/Postgres).

---

## O que há aqui
- Bot Telegram para coletar dados, aceitar uploads e gerar relatórios.
- Extração simples de dados de PDFs/XLSX/CSV.
- Análise financeira básica (risco / limite) e parecer com Gemini.
- Geração de relatório em PDF.
- Persistência de análises em banco via SQLAlchemy (SQLite por padrão).
- Dockerfile e docker-compose (opcional com Postgres).

---

## Pré-requisitos
- Python 3.10+
- Git (opcional)
- Conta/Chave Gemini (google-generativeai)
- Token do bot do Telegram
- (Opcional) Docker & Docker Compose para deploy

---

## Setup local (SQLite - recomendado para teste)
1. Clone:
```bash
git clone https://github.com/seuusuario/FinCreditAI.git
cd FinCreditAI
