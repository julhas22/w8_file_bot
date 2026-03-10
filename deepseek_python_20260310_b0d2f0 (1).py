from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
import os

# Store in environment variable instead!
TOKEN = os.environ.get("BOT_TOKEN", "8746514460:AAGcha7kXPgSVi6T_yn6YJT9gKk9kuUTNwc)

user_files = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if args:
        # Handle file retrieval by file_id
        file_id = args[0]
        await update.message.reply_text(f"Attempting to retrieve file: {file_id}")
        # You would need additional logic to send the file back
    else:
        keyboard = [
            [InlineKeyboardButton("📤 Upload File", callback_data="upload")],
            [InlineKeyboardButton("📁 My Files", callback_data="files")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text("📂 Welcome to File Storage Bot", reply_markup=reply_markup)

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id

    if query.data == "upload":
        await query.message.reply_text("📤 Please send a file (photo, video, document).\nMax size: 4GB")

    elif query.data == "files":
        if user_id not in user_files or not user_files[user_id]:
            await query.message.reply_text("❌ No files uploaded yet.")
            return
        
        text = "📁 Your Files:\n\n"
        for i, (file_id, file_name) in enumerate(user_files[user_id]):
            # This is a placeholder - you'd need a proper way to generate shareable links
            text += f"{i+1}. 📄 {file_name}\nFile ID: `{file_id}`\n\n"
        
        await query.message.reply_text(text)

async def save_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    file = None
    file_name = "Unknown"
    
    if update.message.document:
        file = update.message.document
        file_name = file.file_name
    elif update.message.video:
        file = update.message.video
        file_name = f"video_{file.file_id[:8]}.mp4"
    elif update.message.photo:
        file = update.message.photo[-1]
        file_name = f"photo_{file.file_id[:8]}.jpg"
    else:
        await update.message.reply_text("❌ Unsupported file type")
        return
    
    file_id = file.file_id
    
    if user_id not in user_files:
        user_files[user_id] = []
        
    user_files[user_id].append((file_id, file_name))
    
    await update.message.reply_text(f"✅ File Saved!\n📄 Name: {file_name}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.Document.ALL | filters.VIDEO | filters.PHOTO, save_file))
    
    print("Bot started...")
    app.run_polling()