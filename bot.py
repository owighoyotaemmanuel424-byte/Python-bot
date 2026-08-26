import asyncio
import datetime
import math
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

async def ask_ai(prompt: str) -> str:
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"AI error: {e}"

async def calc(expression: str) -> str:
    try:
        allowed = {"math": math}
        result = eval(expression, {"__builtins__": None}, allowed)
        return f"Result: {result}"
    except:
        return "Couldn't calculate that. Try: 2+2*3"

async def get_time() -> str:
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"Lagos time: {now}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hey! I'm your Gemini Utility Bot 🤖\nUse /ai, /calc, /time, /summarize, /translate")

async def ai_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = ' '.join(context.args)
    if not question: return await update.message.reply_text("Usage: /ai explain crypto")
    reply = await ask_ai(question)
    await update.message.reply_text(reply)

async def calc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    expression = ' '.join(context.args)
    await update.message.reply_text(await calc(expression))

async def time_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(await get_time())

async def summarize_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = ' '.join(context.args)
    prompt = f"Summarize this in 3 bullet points:\n\n{text}"
    await update.message.reply_text(await ask_ai(prompt))

async def translate_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = ' '.join(context.args)
    prompt = f"Translate this to English, Yoruba, and Nigerian Pidgin: {text}"
    await update.message.reply_text(await ask_ai(prompt))

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply = await ask_ai(update.message.text)
    await update.message.reply_text(reply)

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("ai", ai_cmd))
app.add_handler(CommandHandler("calc", calc_cmd))
app.add_handler(CommandHandler("time", time_cmd))
app.add_handler(CommandHandler("summarize", summarize_cmd))
app.add_handler(CommandHandler("translate", translate_cmd))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("Gemini Utility Bot is running...")
app.run_polling()
