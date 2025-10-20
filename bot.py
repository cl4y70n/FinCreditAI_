import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler, filters,
    ContextTypes, ConversationHandler
)
from utils import TELEGRAM_TOKEN, log, validate_cpf
from document_reader import extract_text_from_pdf, parse_excel, parse_financial_data_from_text
from analyzer import analyze_credit
from report import generate_pdf_report

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Estados da conversa
ASK_NAME, ASK_CPF, ASK_INCOME, ASK_DEBTS, ASK_CREDIT_VALUE, ASK_SCORE, WAITING_UPLOAD = range(7)

# Memória curta por chat_id
chat_memory = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    chat_memory[chat_id] = {}
    await update.message.reply_text(
        "Olá! Sou o FinCreditAI, seu assistente financeiro virtual. "
        "Vamos começar sua análise de crédito. Qual é seu nome completo?"
    )
    return ASK_NAME

async def ask_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    chat_memory[chat_id]['name'] = update.message.text
    await update.message.reply_text("Agora me informe seu CPF ou CNPJ:")
    return ASK_CPF

async def ask_cpf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    cpf = update.message.text
    if not validate_cpf(cpf):
        await update.message.reply_text("CPF/CNPJ inválido. Digite novamente:")
        return ASK_CPF
    chat_memory[chat_id]['cpf'] = cpf
    await update.message.reply_text("Informe sua renda mensal (somente números):")
    return ASK_INCOME

async def ask_income(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        income = float(update.message.text.replace(',', '.'))
        chat_memory[chat_id]['income'] = income
    except ValueError:
        await update.message.reply_text("Número inválido. Digite sua renda mensal novamente:")
        return ASK_INCOME
    await update.message.reply_text("Informe o valor total das suas dívidas (somente números):")
    return ASK_DEBTS

async def ask_debts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        debts = float(update.message.text.replace(',', '.'))
        chat_memory[chat_id]['debts'] = debts
    except ValueError:
        await update.message.reply_text("Número inválido. Digite novamente o valor total das dívidas:")
        return ASK_DEBTS
    await update.message.reply_text("Qual o valor de crédito desejado?")
    return ASK_CREDIT_VALUE

async def ask_credit_value(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        credit_value = float(update.message.text.replace(',', '.'))
        chat_memory[chat_id]['credit_value'] = credit_value
    except ValueError:
        await update.message.reply_text("Número inválido. Digite novamente o valor de crédito desejado:")
        return ASK_CREDIT_VALUE
    await update.message.reply_text("Informe seu score (opcional, digite 0 se não tiver):")
    return ASK_SCORE

async def ask_score(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        score = int(update.message.text)
        chat_memory[chat_id]['score'] = score
    except ValueError:
        chat_memory[chat_id]['score'] = 0
    await update.message.reply_text(
        "Ótimo! Agora você pode enviar documentos com comprovantes, PDFs ou planilhas, ou digite /skip para pular."
    )
    return WAITING_UPLOAD

async def skip_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    await update.message.reply_text("Processando sua análise...")
    await process_analysis(chat_id, update)
    return ConversationHandler.END

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    file = await update.message.document.get_file()
    file_path = f"temp_{chat_id}"
    await file.download_to_drive(file_path)
    data = {}
    if file_path.endswith(".pdf"):
        text = extract_text_from_pdf(file_path)
        data = parse_financial_data_from_text(text)
    elif file_path.endswith(".xlsx") or file_path.endswith(".csv"):
        data = parse_excel(file_path)
    chat_memory[chat_id].update(data)
    await update.message.reply_text("Arquivo processado. Gerando análise...")
    await process_analysis(chat_id, update)
    return ConversationHandler.END

async def process_analysis(chat_id, update):
    user_data = chat_memory.get(chat_id, {})
    analysis = analyze_credit(user_data)
    pdf_path = generate_pdf_report(chat_id, user_data, analysis)
    await update.message.reply_document(open(pdf_path, "rb"))
    log(f"Análise enviada para chat_id {chat_id}")

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start), CommandHandler('analise', start)],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_name)],
            ASK_CPF: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_cpf)],
            ASK_INCOME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_income)],
            ASK_DEBTS: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_debts)],
            ASK_CREDIT_VALUE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_credit_value)],
            ASK_SCORE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_score)],
            WAITING_UPLOAD: [
                CommandHandler('skip', skip_upload),
                MessageHandler(filters.Document.ALL, handle_file)
            ]
        },
        fallbacks=[CommandHandler('cancel', lambda u,c: ConversationHandler.END)]
    )

    app.add_handler(conv_handler)

    print("Bot iniciado. Rodando polling.")
    app.run_polling()

if __name__ == "__main__":
    main()
