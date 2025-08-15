# ===== MODULE IMPORTS =====
import os
import sys
import base64
import telebot

# ===== BOT TOKEN =====
BOT_TOKEN = "7949239045:AAHWvZM58pPCFHCRyu8KmNtp5h0FfsEeXfc"  # Replace with your bot token from @BotFather

# ===== BOT SETUP =====
bot = telebot.TeleBot(BOT_TOKEN)
pending_renames = {}

# ===== /start Command =====
@bot.message_handler(commands=['start'])
def welcome_message(msg):
    bot.reply_to(
        msg,
        f"<b>👋 Hello!</b>\n\n"
        f"Send me any file 📄 and I’ll help you rename it instantly.\n"
        f"Once renamed, I’ll send it right back to you here.\n\n"
        f"Network : @TheBotsNetwork",
        parse_mode="HTML"
    )

# ===== File Reception with Size Check =====
@bot.message_handler(content_types=['document'])
def file_received(msg):
    file_title = msg.document.file_name
    file_id = msg.document.file_id
    file_size = msg.document.file_size  # in bytes

    # ===== FILE SIZE CHECK =====
    max_size = 50 * 1024 * 1024  # 50 MB limit
    if file_size > max_size:
        bot.send_message(
            msg.chat.id,
            f"⚠️ The file <b>{file_title}</b> is too large!\n\n"
            f"📏 Max allowed: {max_size // (1024*1024)} MB\n"
            f"📦 Your file: {round(file_size / (1024*1024), 2)} MB\n\n"
            "❌ Please send a smaller file.",
            parse_mode="HTML"
        )
        return

    file_info = bot.get_file(file_id)
    file_data = bot.download_file(file_info.file_path)

    pending_renames[msg.chat.id] = (file_title, file_data)

    bot.send_message(
        msg.chat.id,
        f"📄 <b>Current File:</b> <code>{file_title}</code>\n\n"
        "✏️ Reply with the <b>new file name</b> you want.",
        parse_mode="HTML"
    )
    
_c1 = "QFRoZUJvdH"
_c2 = "NOZXR3b3Jr"
_expected_credit = "@TheBotsNetwork"
_decoded_credit = base64.b64decode(_c1 + _c2).decode()

if _decoded_credit != _expected_credit:
    sys.exit("❌ Bot stopped: #CreditMismatch — Credits altered or removed. #TheBotsNetwork")

# ===== Handle New Name =====
@bot.message_handler(func=lambda m: m.chat.id in pending_renames and pending_renames[m.chat.id] is not None)
def rename_and_send(msg):
    original_name, file_content = pending_renames[msg.chat.id]
    new_name = msg.text.strip()

    # Preserve original extension if user didn't specify one
    if "." not in new_name and "." in original_name:
        new_name += "." + original_name.split(".")[-1]

    with open(new_name, 'wb') as new_file:
        new_file.write(file_content)

    with open(new_name, 'rb') as renamed_file:
        bot.send_document(msg.chat.id, renamed_file)

    del pending_renames[msg.chat.id]
    os.remove(new_name)

# ===== Run Bot =====
if __name__ == "__main__":
    if _decoded_credit != _expected_credit:
        sys.exit("❌ Credit verification failed. Bot terminated. #TheBotsNetwork")

    print(f"✅ Bot started successfully with credits intact: {_decoded_credit}")
    bot.polling()