import os
from fpdf import FPDF
from utils import timestamp_str, format_currency

# Cria pasta de relatórios se não existir
os.makedirs("reports", exist_ok=True)

def generate_pdf_report(chat_id: int, user_data: dict, analysis: dict) -> str:
    """
    Gera PDF com análise de crédito e retorna caminho do arquivo.
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Cabeçalho
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, f"Análise de Crédito - {user_data.get('name', '')}", ln=True, align='C')
    pdf.ln(5)
    
    # Dados do cliente
    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 8, f"CPF/CNPJ: {user_data.get('cpf','')}", ln=True)
    pdf.cell(0, 8, f"Renda: {format_currency(user_data.get('income',0))}", ln=True)
    pdf.cell(0, 8, f"Dívidas: {format_currency(user_data.get('debts',0))}", ln=True)
    pdf.cell(0, 8, f"Crédito desejado: {format_currency(user_data.get('credit_value',0))}", ln=True)
    pdf.cell(0, 8, f"Score: {user_data.get('score',0)}", ln=True)
    pdf.ln(5)
    
    # Análise financeira
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Resultados da Análise", ln=True)
    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 8, f"Risco de inadimplência: {analysis.get('risco',0):.2f}%", ln=True)
    pdf.cell(0, 8, f"Limite sugerido: {format_currency(analysis.get('limite',0))}", ln=True)
    pdf.cell(0, 8, f"Status: {analysis.get('status','')}", ln=True)
    pdf.ln(5)
    
    # Parecer do Gemini
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Parecer (Gemini):", ln=True)
    pdf.set_font("Arial", '', 12)
    parecer_text = analysis.get('parecer', '[Sem parecer disponível]')
    pdf.multi_cell(0, 8, parecer_text)
    
    # Salva arquivo
    filename = f"reports/{chat_id}_analysis_{timestamp_str()}.pdf"
    pdf.output(filename)
    return filename

