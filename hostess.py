import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv

# Conexión a la bóveda de seguridad
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
SEDE = os.getenv('SEDE_OPERATIVA')
REPRESENTANTE = os.getenv('REPRESENTANTE_LEGAL_VASER')

bot = telebot.TeleBot(TOKEN)

def generar_teclado_matriz():
    teclado = InlineKeyboardMarkup(row_width=1)
    btn_vaser = InlineKeyboardButton("🏥 Vaser Lipo Center", url="https://t.me/drtapiaoficial")
    btn_audio = InlineKeyboardButton("🎙️ Motor IA de Voz", callback_data="modulo_audio")
    btn_soporte = InlineKeyboardButton("📍 Sede y Auditoría Legal", callback_data="info_legal")
    teclado.add(btn_vaser, btn_audio, btn_soporte)
    return teclado

@bot.message_handler(commands=['start', 'inicio', 'matriz'])
def inicializar_sistema(message):
    texto = (
        "💠 *SISTEMA MATRIZ EN LÍNEA*\n\n"
        "Bienvenido. Soy la Hostess IA.\n"
        "He sido estructurada bajo arquitectura modular para gestionar el flujo operativo.\n\n"
        "Selecciona el módulo al que deseas acceder:"
    )
    bot.reply_to(message, texto, parse_mode='Markdown', reply_markup=generar_teclado_matriz())

@bot.callback_query_handler(func=lambda call: True)
def manejador_callbacks(call):
    if call.data == "modulo_audio":
        bot.answer_callback_query(call.id, "Conectando al Motor...")
        bot.send_message(call.message.chat.id, "⚠️ *Aviso:* Motor de Audio en fase de integración local.", parse_mode='Markdown')
    elif call.data == "info_legal":
        info = (f"🏛 *Información Corporativa*\n\n"
                f"🔹 *Sede Central:* {SEDE}\n"
                f"🔹 *Representación Legal (Vaser Lipo Center S.R.L.):* {REPRESENTANTE}")
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, info, parse_mode='Markdown')

if __name__ == '__main__':
    print("💠 [NÚCLEO ACTIVO] Hostess IA ejecutándose desde /core/hostess.py...")
    bot.infinity_polling()
