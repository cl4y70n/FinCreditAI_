"""
document_reader.py

Funções para extrair texto e dados financeiros de PDFs e planilhas.
Retorna um dicionário padronizado:
{
    "renda": float or None,
    "despesas": float or None,
    "saldo": float or None,
    "raw_text": "..."
}
"""

import re
import os
import io
from typing import Dict, Any
import pandas as pd
from PyPDF2 import PdfReader

def extract_text_from_pdf(path: str) -> str:
    """Extrai texto básico de um PDF usando PyPDF2."""
    try:
        reader = PdfReader(path)
        text = []
        for page in reader.pages:
            text.append(page.extract_text() or "")
        return "\n".join(text)
    except Exception as e:
        return f""

def parse_financial_data_from_text(text: str) -> Dict[str, Any]:
    """Heurística simples (regex) para capturar renda/despesas/saldo do texto."""
    # Regex para capturar valores monetários
    currency_regex = r"(?:R\$|\$)?\s?([0-9\.\,]{3,}|[0-9]+(?:[\.,][0-9]{2})?)"

    # Procura palavras chave + valor próximos
    renda = None
    despesas = None
    saldo = None

    # Procurar expressões comuns
    patterns = {
        "renda": [r"renda[:\s]*", r"salário[:\s]*", r"salario[:\s]*", r"receita[:\s]*", r"income[:\s]*"],
        "despesas": [r"despesa[:\s]*", r"despesas[:\s]*", r"gastos[:\s]*"],
        "saldo": [r"saldo[:\s]*", r"dispon[íi]vel[:\s]*"]
    }

    def find_first(patterns_list):
        for p in patterns_list:
            m = re.search(p + r"([^\n\r]{0,40})", text, flags=re.I)
            if m:
                snippet = m.group(1)
                # buscar valor dentro do snippet
                val = re.search(r"([0-9\.,]+)", snippet)
                if val:
                    return val.group(1)
        return None

    def parse_val(v):
        if not v:
            return None
        v_clean = v.replace(".", "").replace(",", ".").strip()
        try:
            return float(v_clean)
        except:
            return None

    r = find_first(patterns["renda"])
    d = find_first(patterns["despesas"])
    s = find_first(patterns["saldo"])

    renda = parse_val(r)
    despesas = parse_val(d)
    saldo = parse_val(s)

    # fallback: procurar qualquer valor grande que pareça renda
    if renda is None:
        all_vals = re.findall(r"([0-9]{1,3}(?:[\.][0-9]{3})*(?:[,]?[0-9]{2})?)", text)
        if all_vals:
            # pega o maior valor como renda aproximada
            nums = []
            for v in all_vals:
                try:
                    v_clean = v.replace(".", "").replace(",", ".")
                    nums.append(float(v_clean))
                except:
                    pass
            if nums:
                renda = max(nums)

    return {"renda": renda, "despesas": despesas, "saldo": saldo, "raw_text": text}

def parse_excel(path: str) -> Dict[str, Any]:
    """Tenta ler planilha e inferir renda/despesas/saldo."""
    try:
        df = pd.read_excel(path)
    except Exception:
        try:
            df = pd.read_csv(path)
        except Exception:
            return {"renda": None, "despesas": None, "saldo": None, "raw_text": ""}

    # heurística: procurar colunas com nomes óbvios
    cols = [c.lower() for c in df.columns]
    renda = None
    despesas = None
    saldo = None

    for c in df.columns:
        name = str(c).lower()
        if "renda" in name or "salario" in name or "income" in name:
            try:
                renda = float(df[c].dropna().astype(float).sum())
            except:
                pass
        if "despesa" in name or "gasto" in name or "expense" in name:
            try:
                despesas = float(df[c].dropna().astype(float).sum())
            except:
                pass
        if "saldo" in name or "balance" in name:
            try:
                saldo = float(df[c].dropna().astype(float).sum())
            except:
                pass

    raw_text = df.head(20).to_string()
    return {"renda": renda, "despesas": despesas, "saldo": saldo, "raw_text": raw_text}
