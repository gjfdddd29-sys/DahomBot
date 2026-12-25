
import os
import ast
import operator
from datetime import datetime
from zoneinfo import ZoneInfo

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

def calculate(expression):
    tree = ast.parse(expression, mode="eval")

    ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }

    def solve(node):
        if isinstance(node, ast.Expression):
            return solve(node.body)

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            left = solve(node.left)
            right = solve(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError()
            return ops[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = solve(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value

        raise ValueError()

    return solve(tree)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "هلا والله! أنا دحوم 🤖🔥\n"
        "اكتب /help عشان تعرف وش أقدر أسوي."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أوامري يا طويل العمر:\n"
        "/start - تشغيل البوت\n"
        "/help - المساعدة\n"
        "/time - الوقت في السعودية\n"
        "/calc 5+5 - آلة حاسبة"
    )


async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    now = datetime.now(ZoneInfo("Asia/Riyadh"))
    await update.message.reply_text(
        "الوقت في السعودية الآن: " + now.strftime("%I:%M %p")
    )


async def calc_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    expression = " ".join(context.args)

    if not expression:
        await update.message.reply_text("اكتب مثال: /calc 10+5")
        return

    try:
        result = calculate(expression)
        await update.message.reply_text(f"الناتج: {result}")
    except Exception:
        await update.message.reply_text("المعادلة غير صحيحة.")


async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message.text.strip().lower()

    if any(word in message for word in ["هلا", "هلا والله", "السلام", "مرحبا"]):
        answer = "يا هلا والله 🔥"
    elif "كيفك" in message:
        answer = "بخير، وش علومك؟ 😎"
    elif "اسمك" in message:
        answer = "أنا دحوم 🤖"
    elif "شكرا" in message or "مشكور" in message:
        answer = "العفو يا الغالي ❤️"
    else:
        answer = "وصلت رسالتك! وش تبي أسوي لك؟"

    await update.message.reply_text(answer)


def main():
    token = os.environ["BOT_TOKEN"]
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("time", time_command))
    app.add_handler(CommandHandler("calc", calc_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))

    app.run_polling()


if __name__ == "__main__":
    main()
