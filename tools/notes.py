"""ابزار یادداشت — ذخیره و خواندن یافته‌های تحقیق در فایل JSON.
هر اجرا یک فایل یادداشت جدا در outputs/ می‌سازد."""
import json
import os
import time

import config
from tools.registry import register_tool

_NOTES = []  # یادداشت‌های همین اجرا در حافظه


def save_note(text: str, source_url: str = "") -> dict:
    """ذخیره یک یادداشت."""
    note = {
        "id": len(_NOTES) + 1,
        "text": text,
        "source_url": source_url,
        "time": time.strftime("%H:%M:%S"),
    }
    _NOTES.append(note)
    return note


def get_notes() -> list[dict]:
    """خواندن همه یادداشت‌های همین اجرا."""
    return list(_NOTES)


def save_notes_to_file(topic: str) -> str:
    """ذخیره یادداشت‌ها در فایل (برای مرور بعدی)."""
    safe = "".join(c for c in topic if c.isalnum() or c in " _-").strip()[:40]
    path = os.path.join(config.OUTPUTS_DIR, f"notes_{safe}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(_NOTES, f, ensure_ascii=False, indent=2)
    return path


def reset_notes() -> None:
    """پاک کردن حافظه یادداشت‌ها (شروع تحقیق جدید)."""
    _NOTES.clear()


# ثبت در لیست مرکزی ابزارها
register_tool("save_note", "ذخیره یک یادداشت تحقیق", save_note)
register_tool("get_notes", "خواندن همه یادداشت‌ها", get_notes)
