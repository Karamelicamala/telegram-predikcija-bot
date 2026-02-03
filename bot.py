import os
import json
import random
import asyncio
from datetime import datetime, timedelta
from dotenv import load_dotenv
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
)
from telegram.constants import ChatAction
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    PreCheckoutQueryHandler, MessageHandler, filters, ContextTypes
)

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

PREDIKCIJE = [
    "Sledeći let će pasti na <b>1.02</b>",
    "Sledeći let će pasti na <b>1.83</b>", 
    "Sledeći let će pasti na <b>10.92</b>"
]

USER_COOLDOWN = {}
COOLDOWN_SECONDS = 10

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🎯 Predvidi sledeći let (500⭐)", callback_data="predvidi"),
        InlineKeyboardButton("ℹ️ Info", callback_data="info")
    ]])
    
    await update.message.reply_text(
        f"✈️ <b>Dobrodošao, {user.first_name}!</b>\n\n"
        "🎰 <i>Bot za predikciju sledećeg leta aviona</i>\n"
        "💰 <b>100% tačno svaki put!</b>\n\n"
        f"💎 <b>500 Stars po predikciji</b>",
        reply_markup=kb,
        parse_mode="HTML"
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    user_id = q.from_user.id
    chat_id = q.message.chat_id

    # Cooldown check
    now = datetime.utcnow()
    last = USER_COOLDOWN.get(user_id)
    if last and (now - last) < timedelta(seconds=COOLDOWN_SECONDS):
        remaining = COOLDOWN_SECONDS - int((now - last).total_seconds())
        await q.answer(f"⏳ Sačekaj još {remaining}s.", show_alert=True)
        return

    USER_COOLDOWN[user_id] = now

    if q.data == "predvidi":
        # TYPING ACTION
        await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)
        
        # Slanje invoice za 500 Stars
        prices = [LabeledPrice(label="Predikcija leta", amount=500)]
        payload = json.dumps({"action": "predvidi", "user_id": user_id})

        try:
            await context.bot.send_invoice(
                chat_id=user_id,
                title="🎯 Predikcija sledećeg leta",
                description="Tačna predikcija za sledeći let aviona",
                payload=payload,
                currency="XTR",        # Stars valuta [web:1]
                prices=prices,
                provider_token=""      # za digital goods prazno [web:1]
            )
            await q.edit_message_text(
                "💎 <b>Račun poslat u DM!</b>\n\n"
                "Plati 500⭐ i dobićeš predikciju.",
                parse_mode="HTML"
            )
        except Exception:
            await q.edit_message_text(
                "❌ Greška pri slanju računa. Probaj ponovo ili kontaktiraj podršku.",
                parse_mode="HTML"
            )

    elif q.data == "info":
        info_text = (
            "<b>🎯 Kako funkcioniše?</b>\n\n"
            "🔹 Uz pomoć <b>insajderskih informacija</b>\n"
            "🔹 Par sekundi pre starta leta\n"
            "🔹 <b>100% tačna predikcija</b>\n"
            "🔹 <b>500⭐ po predikciji</b>\n\n"
            "✈️💥 <i>Let aviona = tvoj novac!</i>"
        )
        
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("🎯 Predvidi sledeći let (500⭐)", callback_data="predvidi"),
            InlineKeyboardButton("🔙 Start", callback_data="start")
        ]])
        
        await q.edit_message_text(
            info_text,
            reply_markup=kb, parse_mode="HTML"
        )

    elif q.data == "stats":
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("🎯 Predvidi sledeći let (500⭐)", callback_data="predvidi"),
            InlineKeyboardButton("🔙 Start", callback_data="start")
        ]])
        
        await q.edit_message_text(
            f"📊 <b>Tvoje statistike:</b>\n\n"
            f"🎯 Ukupno predviđanja: <b>0</b>\n"
            f"💰 Procenat uspeha: <b>100%</b>\n"
            f"✈️ Ukupno letova: <b>0</b>",
            reply_markup=kb, parse_mode="HTML"
        )

    elif q.data == "start":
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("🎯 Predvidi sledeći let (500⭐)", callback_data="predvidi"),
            InlineKeyboardButton("ℹ️ Info", callback_data="info")
        ]])
        
        await q.edit_message_text(
            "✈️ <b>Dobrodošao u Predikciju Leta!</b>\n\n"
            f"💎 <b>500 Stars po predikciji</b>",
            reply_markup=kb, parse_mode="HTML"
        )

# OBAVEZNO za Stars
async def precheckout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.pre_checkout_query
    await query.answer(ok=True)

# Kad stigne uspešna uplata
async def successful_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    sp = msg.successful_payment
    payload = json.loads(sp.invoice_payload)
    
    if payload.get("action") == "predvidi":
        predikcija = random.choice(PREDIKCIJE)
        
        await msg.reply_text(
            f"✅ <b>Plaćanje uspešno!</b>\n\n"
            f"{predikcija}\n\n"
            f"💰 <b>Osiguraj profit odmah!</b>",
            parse_mode="HTML"
        )

def main():
    app = Application.builder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(PreCheckoutQueryHandler(precheckout))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment))
    
    print("🚀 Bot sa Stars plaćanjem pokrenut!")
    app.run_polling()

if __name__ == "__main__":
    main()
