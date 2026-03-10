import os
import logging
from telegram import Update, ChatPermissions
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from datetime import datetime, timedelta

# ✅ إعداد السجل لمتابعة الأخطاء
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# ✅ توكن البوت من متغيرات البيئة
TOKEN = os.environ.get("BOT_TOKEN")

# ============================
# 🔧 دوال مساعدة
# ============================

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """التحقق إذا كان المرسل أدمن"""
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    admins = await context.bot.get_chat_administrators(chat_id)
    return any(admin.user.id == user_id for admin in admins)

# ============================
# 📌 أوامر البوت
# ============================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """رسالة الترحيب"""
    await update.message.reply_text(
        "👋 مرحباً! أنا بوت إدارة المجموعات\n\n"
        "📋 الأوامر المتاحة:\n"
        "/ban - حظر مستخدم (رد على رسالته)\n"
        "/unban - رفع الحظر\n"
        "/mute - كتم مستخدم\n"
        "/unmute - رفع الكتم\n"
        "/kick - طرد مستخدم\n"
        "/warn - تحذير مستخدم\n"
        "/rules - عرض قواعد المجموعة\n"
        "/info - معلومات المجموعة\n"
        "/help - قائمة الأوامر"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """قائمة المساعدة"""
    await update.message.reply_text(
        "🛠 قائمة الأوامر:\n\n"
        "🔨 للأدمن فقط:\n"
        "/ban @username - حظر مستخدم\n"
        "/unban @username - رفع الحظر\n"
        "/mute @username - كتم مستخدم\n"
        "/unmute @username - رفع الكتم\n"
        "/kick @username - طرد مستخدم\n"
        "/warn @username - تحذير مستخدم\n\n"
        "📖 للجميع:\n"
        "/rules - قواعد المجموعة\n"
        "/info - معلومات المجموعة\n\n"
        "💡 تلميح: يمكنك الرد على رسالة المستخدم مباشرة بدلاً من كتابة اسمه"
    )

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حظر مستخدم"""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return

    user_to_ban = None

    # الرد على رسالة مباشرة
    if update.message.reply_to_message:
        user_to_ban = update.message.reply_to_message.from_user
    elif context.args:
        # استخدام اسم المستخدم
        try:
            user_to_ban = await context.bot.get_chat(context.args[0])
        except:
            await update.message.reply_text("❌ لم أجد هذا المستخدم!")
            return

    if not user_to_ban:
        await update.message.reply_text("⚠️ رد على رسالة المستخدم أو اكتب: /ban @username")
        return

    await context.bot.ban_chat_member(update.effective_chat.id, user_to_ban.id)
    await update.message.reply_text(f"🚫 تم حظر {user_to_ban.first_name} بنجاح!")

async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """رفع الحظر"""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return

    if not context.args:
        await update.message.reply_text("⚠️ اكتب: /unban @username")
        return

    try:
        user = await context.bot.get_chat(context.args[0])
        await context.bot.unban_chat_member(update.effective_chat.id, user.id)
        await update.message.reply_text(f"✅ تم رفع الحظر عن {user.first_name}!")
    except:
        await update.message.reply_text("❌ حدث خطأ، تأكد من اسم المستخدم")

async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """كتم مستخدم لمدة ساعة"""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return

    user_to_mute = None

    if update.message.reply_to_message:
        user_to_mute = update.message.reply_to_message.from_user
    elif context.args:
        try:
            user_to_mute = await context.bot.get_chat(context.args[0])
        except:
            await update.message.reply_text("❌ لم أجد هذا المستخدم!")
            return

    if not user_to_mute:
        await update.message.reply_text("⚠️ رد على رسالة المستخدم أو اكتب: /mute @username")
        return

    until = datetime.now() + timedelta(hours=1)
    permissions = ChatPermissions(can_send_messages=False)
    await context.bot.restrict_chat_member(
        update.effective_chat.id,
        user_to_mute.id,
        permissions=permissions,
        until_date=until
    )
    await update.message.reply_text(f"🔇 تم كتم {user_to_mute.first_name} لمدة ساعة!")

async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """رفع الكتم"""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return

    user_to_unmute = None

    if update.message.reply_to_message:
        user_to_unmute = update.message.reply_to_message.from_user

    if not user_to_unmute:
        await update.message.reply_text("⚠️ رد على رسالة المستخدم")
        return

    permissions = ChatPermissions(
        can_send_messages=True,
        can_send_media_messages=True,
        can_send_polls=True,
        can_send_other_messages=True
    )
    await context.bot.restrict_chat_member(
        update.effective_chat.id,
        user_to_unmute.id,
        permissions=permissions
    )
    await update.message.reply_text(f"🔊 تم رفع الكتم عن {user_to_unmute.first_name}!")

async def kick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """طرد مستخدم (بدون حظر)"""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return

    user_to_kick = None

    if update.message.reply_to_message:
        user_to_kick = update.message.reply_to_message.from_user

    if not user_to_kick:
        await update.message.reply_text("⚠️ رد على رسالة المستخدم")
        return

    chat_id = update.effective_chat.id
    await context.bot.ban_chat_member(chat_id, user_to_kick.id)
    await context.bot.unban_chat_member(chat_id, user_to_kick.id)  # طرد بدون حظر
    await update.message.reply_text(f"👢 تم طرد {user_to_kick.first_name}!")

# تخزين التحذيرات (مؤقت - يُعاد ضبطه عند إعادة تشغيل البوت)
warnings = {}

async def warn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تحذير مستخدم - عند 3 تحذيرات يتم الحظر تلقائياً"""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ هذا الأمر للأدمن فقط!")
        return

    user_to_warn = None

    if update.message.reply_to_message:
        user_to_warn = update.message.reply_to_message.from_user

    if not user_to_warn:
        await update.message.reply_text("⚠️ رد على رسالة المستخدم")
        return

    user_id = user_to_warn.id
    chat_id = update.effective_chat.id
    key = f"{chat_id}_{user_id}"

    warnings[key] = warnings.get(key, 0) + 1
    count = warnings[key]

    if count >= 3:
        await context.bot.ban_chat_member(chat_id, user_id)
        warnings[key] = 0
        await update.message.reply_text(
            f"🚫 {user_to_warn.first_name} وصل إلى 3 تحذيرات وتم حظره تلقائياً!"
        )
    else:
        await update.message.reply_text(
            f"⚠️ تحذير لـ {user_to_warn.first_name}\n"
            f"عدد التحذيرات: {count}/3\n"
            f"عند 3 تحذيرات سيتم الحظر تلقائياً!"
        )

async def rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض قواعد المجموعة"""
    await update.message.reply_text(
        "📜 قواعد المجموعة:\n\n"
        "1️⃣ الاحترام المتبادل بين الأعضاء\n"
        "2️⃣ ممنوع السبّ والشتم\n"
        "3️⃣ ممنوع الإعلانات بدون إذن\n"
        "4️⃣ ممنوع الإزعاج والسبام\n"
        "5️⃣ التزم بموضوع المجموعة\n\n"
        "⚠️ مخالفة القواعد = تحذير ثم حظر!"
    )

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معلومات المجموعة"""
    chat = update.effective_chat
    count = await context.bot.get_chat_member_count(chat.id)
    await update.message.reply_text(
        f"ℹ️ معلومات المجموعة:\n\n"
        f"📛 الاسم: {chat.title}\n"
        f"🆔 الـ ID: {chat.id}\n"
        f"👥 عدد الأعضاء: {count}\n"
        f"📝 النوع: {chat.type}"
    )

async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ترحيب بالأعضاء الجدد"""
    for member in update.message.new_chat_members:
        if not member.is_bot:
            await update.message.reply_text(
                f"👋 أهلاً وسهلاً {member.first_name} في مجموعتنا!\n"
                f"اكتب /rules لمعرفة قواعد المجموعة 📜"
            )

# ============================
# 🚀 تشغيل البوت
# ============================

def main():
    if not TOKEN:
        print("❌ خطأ: لم يتم تعيين BOT_TOKEN في متغيرات البيئة!")
        return

    app = ApplicationBuilder().token(TOKEN).build()

    # تسجيل الأوامر
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("unban", unban))
    app.add_handler(CommandHandler("mute", mute))
    app.add_handler(CommandHandler("unmute", unmute))
    app.add_handler(CommandHandler("kick", kick))
    app.add_handler(CommandHandler("warn", warn))
    app.add_handler(CommandHandler("rules", rules))
    app.add_handler(CommandHandler("info", info))

    # ترحيب بالأعضاء الجدد
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_member))

    print("✅ البوت يعمل الآن...")
    app.run_polling()

if __name__ == "__main__":
    main()
