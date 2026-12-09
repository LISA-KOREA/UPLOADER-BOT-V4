# ©️ LISA-KOREA | @LISA_FAN_LK | NT_BOT_CHANNEL




import logging
import os
import random
from pathlib import Path

from PIL import Image
from hachoir.metadata import extractMetadata
from hachoir.parser import createParser
from pyrogram import Client, enums, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from plugins.config import Config
from plugins.database.add import AddUser
from plugins.database.database import db
from plugins.functions.forcesub import handle_force_subscribe
from plugins.functions.help_Nekmo_ffmpeg import take_screen_shot
from plugins.script import Translation

logger = logging.getLogger(__name__)
logging.getLogger("pyrogram").setLevel(logging.WARNING)


@Client.on_message(filters.photo)
async def save_photo(bot: Client, update: Message):
    await AddUser(bot, update)
    if Config.UPDATES_CHANNEL and await handle_force_subscribe(bot, update) == 400:
        return

    thumb_path = Path(Config.DOWNLOAD_LOCATION) / f"{update.from_user.id}.jpg"
    await bot.download_media(message=update, file_name=str(thumb_path))

    try:
        with Image.open(thumb_path) as img:
            img = img.convert("RGB")
            img.thumbnail((320, 320), Image.Resampling.LANCZOS)
            img.save(thumb_path, "JPEG", quality=85)
    except Exception as e:
        logger.warning("Failed to process thumbnail for %s: %s", update.from_user.id, e)

    await update.reply_text(Translation.SAVED_CUSTOM_THUMB_NAIL)
    await db.set_thumbnail(update.from_user.id, thumbnail=update.photo.file_id)


@Client.on_message(filters.command("delthumb"))
async def delete_thumbnail(bot: Client, update: Message):
    await AddUser(bot, update)
    if Config.UPDATES_CHANNEL and await handle_force_subscribe(bot, update) == 400:
        return

    thumb_path = Path(Config.DOWNLOAD_LOCATION) / f"{update.from_user.id}.jpg"
    thumb_path.unlink(missing_ok=True)
    await db.set_thumbnail(update.from_user.id, thumbnail=None)
    await update.reply_text(Translation.DEL_ETED_CUSTOM_THUMB_NAIL)


@Client.on_message(filters.command("showthumb"))
async def view_thumbnail(bot: Client, update: Message):
    await AddUser(bot, update)
    if Config.UPDATES_CHANNEL and await handle_force_subscribe(bot, update) == 400:
        return

    thumbnail = await db.get_thumbnail(update.from_user.id)
    if thumbnail:
        await bot.send_photo(
            chat_id=update.chat.id,
            photo=thumbnail,
            caption="Your custom thumbnail 🏞",
            reply_markup=InlineKeyboardMarkup(
                [[
                    InlineKeyboardButton(
                        "🗑 Delete Thumbnail",
                        callback_data="deleteThumbnail",
                        style=enums.ButtonStyle.DANGER
                    )
                ]]
            ),
        )
    else:
        await update.reply_text("No custom thumbnail set 😐")


async def Gthumb01(bot: Client, update: Message) -> str | None:
    db_thumb = await db.get_thumbnail(update.from_user.id)
    if not db_thumb:
        return None

    thumb_path = Path(Config.DOWNLOAD_LOCATION) / f"{update.from_user.id}.jpg"
    await bot.download_media(message=db_thumb, file_name=str(thumb_path))

    try:
        with Image.open(thumb_path) as img:
            img = img.convert("RGB")
            img = img.resize((100, 100), Image.Resampling.LANCZOS)
            img.save(thumb_path, "JPEG", quality=85)
        return str(thumb_path)
    except Exception as e:
        logger.error("Gthumb01 failed for user %s: %s", update.from_user.id, e)
        return None


async def Gthumb02(bot: Client, update: Message, duration: int, download_directory: str) -> str | None:
    db_thumb = await db.get_thumbnail(update.from_user.id)
    if db_thumb:
        thumb_path = Path(Config.DOWNLOAD_LOCATION) / f"{update.from_user.id}.jpg"
        return await bot.download_media(message=db_thumb, file_name=str(thumb_path))

    if duration > 1:
        return await take_screen_shot(
            download_directory,
            os.path.dirname(download_directory),
            random.randint(0, duration - 1)
        )
    return None


def extract_media_info(path: str) -> tuple[int, int, int]:
    width = height = duration = 0
    try:
        with createParser(path) as parser:
            metadata = extractMetadata(parser)
            if metadata:
                if metadata.has("duration"):
                    duration = metadata.get("duration").seconds
                if metadata.has("width"):
                    width = metadata.get("width")
                if metadata.has("height"):
                    height = metadata.get("height")
    except Exception as e:
        logger.debug("Metadata extraction failed for %s: %s", path, e)
    return width, height, duration


async def Mdata01(download_directory: str) -> tuple[int, int, int]:
    return extract_media_info(download_directory)


async def Mdata02(download_directory: str) -> tuple[int, int]:
    width, _, duration = extract_media_info(download_directory)
    return width, duration


async def Mdata03(download_directory: str) -> int:
    _, _, duration = extract_media_info(download_directory)
    return duration
