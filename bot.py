import logging
import sqlite3
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

TOKEN = "8723355758:AAGUTMi_bjKXJaujJlOJgTfNxQftvBv6MHI"
ADMIN_ID = 5891334501  # Agar admin id bilsangiz, bu yerga yozing; bo'lmasa hamma /admin buyrug'ini ishlatishi mumkin.

DB_PATH = "homework_bot.db"

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            due_date TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS completions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT,
            task_id INTEGER NOT NULL,
            completed_at TEXT NOT NULL,
            content_type TEXT,
            content_text TEXT,
            content_file_id TEXT,
            FOREIGN KEY(task_id) REFERENCES tasks(id)
        )
        """
    )
    cursor.execute("PRAGMA table_info(completions)")
    existing_columns = [row[1] for row in cursor.fetchall()]
    if "content_type" not in existing_columns:
        cursor.execute("ALTER TABLE completions ADD COLUMN content_type TEXT")
    if "content_text" not in existing_columns:
        cursor.execute("ALTER TABLE completions ADD COLUMN content_text TEXT")
    if "content_file_id" not in existing_columns:
        cursor.execute("ALTER TABLE completions ADD COLUMN content_file_id TEXT")
    conn.commit()
    conn.close()


def add_task(title: str, description: str, due_date: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, description, due_date, created_at) VALUES (?, ?, ?, ?)",
        (title, description, due_date, datetime.utcnow().isoformat())
    )
    conn.commit()
    task_id = cursor.lastrowid
    conn.close()
    return task_id


def get_task(task_id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, due_date FROM tasks WHERE id = ?", (task_id,))
    task = cursor.fetchone()
    conn.close()
    return task


def list_tasks():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, due_date FROM tasks ORDER BY due_date ASC, created_at ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def completion_exists(user_id: int, task_id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id FROM completions WHERE user_id = ? AND task_id = ?",
        (user_id, task_id)
    )
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


def save_completion(user_id: int, username: str, task_id: int, content_type: str, content_text: str, content_file_id: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO completions (user_id, username, task_id, completed_at, content_type, content_text, content_file_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (user_id, username, task_id, datetime.utcnow().isoformat(), content_type, content_text, content_file_id)
    )
    conn.commit()
    conn.close()


def task_status(task_id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id, username, completed_at, content_type, content_text, content_file_id FROM completions WHERE task_id = ? ORDER BY completed_at DESC",
        (task_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def list_user_completed(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT task_id, completed_at FROM completions WHERE user_id = ? ORDER BY completed_at DESC",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def delete_task(task_id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM completions WHERE task_id = ?", (task_id,))
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "Assalomu alaykum! Men uy ishi botiman.\n"
        "Adminlar yangi vazifalarni e'lon qiladi va sizlar ularni bajarganingizni belgilaysiz.\n\n"
        "Buyruqlar:\n"
        "/tasks - barcha vazifalarni ko'rish\n"
        "/done <id> - vazifani bajarilgan deb belgilash\n"
        "/mytasks - siz bajargan vazifalar\n"
        "/status <id> - vazifaning holati\n"
        "/delete <id> - admin vazifani o'chirish\n"
        "/admin - admin uchun yuqori darajali buyruqlar\n"
    )
    await update.message.reply_text(text)


async def tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rows = list_tasks()
    if not rows:
        await update.message.reply_text("Hozircha vazifalar mavjud emas.")
        return

    reply = "Barcha vazifalar:\n\n"
    for row in rows:
        task_id, title, description, due_date = row
        reply += f"ID: {task_id}\nVazifa: {title}\nIzoh: {description or 'yoʻq'}\nMuddati: {due_date or 'ko\'rsatilmagan'}\n\n"
    await update.message.reply_text(reply)


async def mytasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    rows = list_user_completed(user.id)
    if not rows:
        await update.message.reply_text("Siz hali hech qanday vazifani yakunlamagansiz.")
        return

    reply = "Siz bajargan vazifalar:\n\n"
    for task_id, completed_at in rows:
        task = get_task(task_id)
        if task:
            reply += f"ID: {task_id} - {task[1]} (bajarildi: {completed_at})\n"
    await update.message.reply_text(reply)


async def done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not context.args:
        await update.message.reply_text("Iltimos, /done <vazifa_id> deb yozing.")
        return
    if context.user_data.get("await_completion") or context.user_data.get("await_name"):
        await update.message.reply_text("Oldingi topshiriq uchun tasdiqlash kutilmoqda. Avvalo uni yakunlang.")
        return
    try:
        task_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Vazifa ID raqam bo'lishi kerak.")
        return

    task = get_task(task_id)
    if not task:
        await update.message.reply_text("Bunday vazifa topilmadi.")
        return

    if completion_exists(user.id, task_id):
        await update.message.reply_text("Siz bu vazifani allaqachon bajarilgan deb belgilagansiz.")
        return

    context.user_data["await_name"] = task_id
    context.user_data["await_name_task"] = task[1]
    await update.message.reply_text(
        f"Vazifa: {task[1]}\n\nIltimos, avvalo o'zingizning to'liq ismingizni yuboring:"
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if ADMIN_ID and update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("Siz admin emassiz.")
        return
    if not context.args:
        await update.message.reply_text("Iltimos, /status <vazifa_id> deb yozing.")
        return
    try:
        task_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Vazifa ID raqam bo'lishi kerak.")
        return

    task = get_task(task_id)
    if not task:
        await update.message.reply_text("Bunday vazifa topilmadi.")
        return

    rows = task_status(task_id)
    if not rows:
        await update.message.reply_text(f"Vazifa '{task[1]}' uchun hali hech kim bajarilmagan.")
        return

    await update.message.reply_text(f"Vazifa: {task[1]}\nHolat:\n")
    for user_id, username, completed_at, content_type, content_text, content_file_id in rows:
        summary = f'@{username or "Noma\'lum"} - {completed_at} ({content_type or "noma\'lum"})'
        if content_text:
            summary += f"\nMatn: {content_text}"
        await update.message.reply_text(summary)
        if content_file_id:
            if content_type == "photo":
                await update.message.reply_photo(content_file_id)
            elif content_type == "video":
                await update.message.reply_video(content_file_id)
            elif content_type == "voice":
                await update.message.reply_voice(content_file_id)
            elif content_type == "audio":
                await update.message.reply_audio(content_file_id)


async def delete_task_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if ADMIN_ID and update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("Siz admin emassiz.")
        return
    if not context.args:
        await update.message.reply_text("Iltimos, /delete <vazifa_id> deb yozing.")
        return
    try:
        task_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Vazifa ID raqam bo'lishi kerak.")
        return

    task = get_task(task_id)
    if not task:
        await update.message.reply_text("Bunday vazifa topilmadi.")
        return

    delete_task(task_id)
    await update.message.reply_text(f"Vazifa '{task[1]}' va uning yakuniy yozuvlari o'chirildi.")


async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if ADMIN_ID and update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("Siz admin emassiz.")
        return

    keyboard = [
        [InlineKeyboardButton("Yangi vazifa qo'shish", callback_data="add_task")],
        [InlineKeyboardButton("Hammasini ko'rish", callback_data="view_tasks")],
    ]
    await update.message.reply_text("Admin panel:", reply_markup=InlineKeyboardMarkup(keyboard))


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "add_task":
        await query.edit_message_text("Vazifa nomini, tavsifini va muddatini quyidagi formatda yuboring:\n\nNomi; Tavsifi; 2026-12-31")
        context.user_data["await_task"] = True
    elif query.data == "view_tasks":
        rows = list_tasks()
        if not rows:
            await query.edit_message_text("Hozircha vazifalar mavjud emas.")
            return
        reply = "Barcha vazifalar:\n\n"
        for row in rows:
            reply += f'ID: {row[0]} - {row[1]} (muddati: {row[3] or "ko\'rsatilmagan"})\n'
        await query.edit_message_text(reply)


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("await_task"):
        text = update.message.text
        parts = [part.strip() for part in text.split(";")]
        if len(parts) < 1:
            await update.message.reply_text("Noto'g'ri format. Iltimos: Nomi; Tavsifi; 2026-12-31")
            return
        title = parts[0]
        description = parts[1] if len(parts) > 1 else ""
        due_date = parts[2] if len(parts) > 2 else ""
        task_id = add_task(title, description, due_date)
        await update.message.reply_text(f"Yangi vazifa qo'shildi. ID: {task_id}")
        context.user_data["await_task"] = False
        return

    if context.user_data.get("await_name"):
        task_id = context.user_data["await_name"]
        task_title = context.user_data.get("await_name_task", "")
        user_name = update.message.text.strip()
        if not user_name:
            await update.message.reply_text("Iltimos, to'liq ismingizni yuboring.")
            return
        context.user_data["await_name"] = None
        context.user_data["await_completion"] = task_id
        context.user_data["await_completion_task"] = task_title
        context.user_data["completion_user_name"] = user_name
        await update.message.reply_text(
            "Raxmat. Endi vazifani bajarilganini isbotlash uchun quyidagi shakllardan birini yuboring:\n"
            "- rasm\n"
            "- video\n"
            "- matn\n"
            "- ovozli xabar\n"
        )
        return

    if context.user_data.get("await_completion"):
        task_id = context.user_data["await_completion"]
        task_title = context.user_data.get("await_completion_task", "")
        user_name = context.user_data.get("completion_user_name", "")
        message = update.message
        content_type = None
        content_text = ""
        content_file_id = None

        if message.text and not message.text.startswith("/"):
            content_type = "text"
            content_text = message.text
        elif message.photo:
            content_type = "photo"
            content_file_id = message.photo[-1].file_id
            content_text = message.caption or ""
        elif message.video:
            content_type = "video"
            content_file_id = message.video.file_id
            content_text = message.caption or ""
        elif message.voice:
            content_type = "voice"
            content_file_id = message.voice.file_id
            content_text = message.caption or ""
        elif message.audio:
            content_type = "audio"
            content_file_id = message.audio.file_id
            content_text = message.caption or ""

        if not content_type:
            await update.message.reply_text(
                "Iltimos, vazifani rasm, video, matn yoki ovozli xabar shaklida yuboring. /done buyrug'ini qaytadan yozmang.")
            return

        save_completion(
            message.from_user.id,
            user_name,
            task_id,
            content_type,
            content_text,
            content_file_id,
        )
        await update.message.reply_text(
            f"Vazifa '{task_title}' muvaffaqiyatli yuborildi va bajarilgan deb belgilandi."
        )
        context.user_data.pop("await_completion", None)
        context.user_data.pop("await_completion_task", None)
        context.user_data.pop("completion_user_name", None)
        return

    await update.message.reply_text("Botni boshqarish uchun /help yoki /start deb yozing.")


def main():
    init_db()
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("tasks", tasks))
    app.add_handler(CommandHandler("mytasks", mytasks))
    app.add_handler(CommandHandler("done", done))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("delete", delete_task_command))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler((filters.TEXT & ~filters.COMMAND) | filters.PHOTO | filters.VIDEO | filters.AUDIO | filters.VOICE, message_handler))

    logger.info("Bot ishga tushurildi...")
    app.run_polling()


if __name__ == "__main__":
    main()
