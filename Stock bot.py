import os, asyncio, nest_asyncio
import yfinance as yf
import mplfinance as mpf
import pandas_ta as ta
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# تفعيل الـ Loop ليعمل على نظام iOS
nest_asyncio.apply()

# التوكن الخاص بك
TOKEN = "8657826074:AAFd8NjjU4sKq8Xp_e9vQ2vrQaONPi5SFDs"

async def analyze(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # استقبال اسم الشركة مباشرة من الرسالة
    symbol = update.message.text.upper().strip()
    
    # فلتر بسيط للتأكد أنه ليس أمراً برمجياً
    if len(symbol) > 7 or symbol.startswith('/'): return

    msg = await update.message.reply_text(f"⏳ جاري تحليل {symbol} الذكي...")

    try:
        # سحب بيانات حقيقية (فريم ساعة وفريم يومي)
        df = yf.download(symbol, period="1mo", interval="1h")
        df_long = yf.download(symbol, period="3mo", interval="1d")

        if df.empty:
            await msg.edit_text("❌ لم أجد بيانات لهذه الشركة. تأكد من الرمز.")
            return

        # حساب المتوسطات (التحليل الفني)
        curr = df['Close'].iloc[-1]
        sma_short = df['Close'].rolling(20).mean().iloc[-1]
        sma_long = df_long['Close'].rolling(20).mean().iloc[-1]

        t_short = "صاعد Bullish 📈" if curr > sma_short else "هابط Bearish 📉"
        t_long = "صاعد Bullish 📈" if curr > sma_long else "هابط Bearish 📉"
        match = "✅ متوافق" if (curr > sma_short and curr > sma_long) or (curr < sma_short and curr < sma_long) else "❌ غير متوافق"

        # رسم الشارت باحترافية
        chart = f"{symbol}.png"
        colors = mpf.make_marketcolors(up='#26a69a', down='#ef5350', edge='inherit', wick='inherit', volume='in')
        style = mpf.make_mpf_style(marketcolors=colors, gridstyle='--', y_on_right=True, facecolor='#131722', edgecolor='#2c2e3a')
        
        mpf.plot(df, type='candle', style=style, savefig=chart, title=f"\n{symbol} Analysis")

        report = (
            f"📋 **تقرير فني — {symbol}**\n"
            f"💰 السعر الحالي: {curr:.2f}\n"
            f"حالة التوافق: {match}\n"
            f"------------------\n"
            f"📈 اتجاه (ساعة): {t_short}\n"
            f"📉 اتجاه (يومي): {t_long}\n"
            f"------------------\n"
            f"🎯 **إشارة التداول:**\n"
            f"{'مناسب للدخول ✅' if t_short.startswith('صاعد') and t_long.startswith('صاعد') else 'السهم للمراقبة فقط 🔴'}"
        )

        await update.message.reply_photo(photo=open(chart, 'rb'), caption=report, parse_mode='Markdown')
        os.remove(chart)
        await msg.delete()

    except Exception as e:
        await msg.edit_text(f"⚠️ خطأ فني: تأكد من رمز السهم (مثل AAPL)")

if __name__ == '__main__':
    app = Application.builder().token(TOKEN).build()
    # الرد على أي نص يرسله المستخدم كأنه اسم شركة
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), analyze))
    
    print("🚀 البوت انطلق الآن على آيفونك!")
    app.run_polling()
