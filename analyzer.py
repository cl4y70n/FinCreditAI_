from utils import call_gemini, log

def analyze_credit(user_data: dict) -> dict:
    """
    Recebe dados do usuário e retorna análise de crédito completa.
    """
    income = user_data.get("income", 0)
    debts = user_data.get("debts", 0)
    credit_value = user_data.get("credit_value", 0)
    score = user_data.get("score", 0)

    # Cálculos financeiros
    risco = (debts / income * 100) if income > 0 else 100
    limite = income * 0.4

    if risco < 30:
        status = "Aprovado"
    elif risco <= 60:
        status = "Análise adicional necessária"
    else:
        status = "Reprovado"

    # Cria prompt para Gemini
    prompt = (
        f"Cliente: {user_data.get('name','')}\n"
        f"Renda: {income}\n"
        f"Dívidas: {debts}\n"
        f"Crédito desejado: {credit_value}\n"
        f"Score: {score}\n"
        f"Risco calculado: {risco:.2f}%\n"
        f"Limite sugerido: {limite:.2f}\n\n"
        f"Elabore um parecer detalhado sobre aprovação de crédito e recomendações financeiras."
    )

    parecer = call_gemini(prompt)

    # Log
    log(f"Análise de {user_data.get('name','')} gerada com status {status}")

    return {
        "risco": risco,
        "limite": limite,
        "status": status,
        "parecer": parecer
    }
