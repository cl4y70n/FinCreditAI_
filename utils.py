import os
import logging
import re
from dotenv import load_dotenv
import google.generativeai as genai
from datetime import datetime

# Carrega variáveis do .env
load_dotenv()

# TODO: Insira seu token do Telegram no .env
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

# TODO: Insira sua API Key Gemini no .env
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configura logging simples
logging.basicConfig(level=logging.INFO)

# Configura Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def log(message: str):
    """
    Log simples para console.
    """
    logging.info(message)

def validate_cpf(cpf: str) -> bool:
    """
    Validação simples de CPF/CNPJ pelo formato (não valida dígitos verificadores).
    Aceita apenas números e pontos/hífens opcionais.
    """
    cpf = re.sub(r'[^0-9]', '', cpf)
    return len(cpf) == 11 or len(cpf) == 14

def format_currency(value: float) -> str:
    """
    Formata número como moeda brasileira.
    Exemplo: 1234.56 -> R$ 1.234,56
    """
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def timestamp_str() -> str:
    """
    Retorna timestamp no formato YYYYMMDD_HHMMSS para nome de arquivos.
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def call_gemini(prompt: str, max_tokens: int = 512) -> str:
    """
    Chama a API Gemini para gerar texto/insights.
    # NOTE: calling Gemini API may incur costs
    """
    if not GEMINI_API_KEY:
        return "[ERRO] GEMINI_API_KEY não configurada no .env"

    try:
        model = genai.TextGenerationModel.from_pretrained("text-bison-001")
        response = model.generate(
            prompt=prompt,
            temperature=0.2,
            max_output_tokens=max_tokens
        )
        return response.candidates[0].output
    except Exception as e:
        return f"[ERRO AO CHAMAR GEMINI]: {str(e)}"


