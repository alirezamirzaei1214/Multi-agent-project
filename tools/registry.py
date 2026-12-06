"""لیست مرکزی ابزارها (Registry).
هر ابزار: نام، توضیح برای مدل، و تابع اجرا.
ایجنت‌ها ابزار را از اینجا صدا می‌زنند تا همه‌جا یک لیست واحد داشته باشیم."""
from typing import Callable

# ساختار: نام ابزار → توضیح کوتاه برای مدل + تابع اجرا
# در فازهای بعدی (web_search, page_reader, notes, ...) اینجا اضافه می‌شوند
TOOL_REGISTRY: dict[str, dict] = {}


def register_tool(name: str, description: str, func: Callable) -> None:
    """ثبت یک ابزار جدید در لیست."""
    TOOL_REGISTRY[name] = {
        "name": name,
        "description": description,
        "func": func,
    }


def run_tool(name: str, **kwargs):
    """اجرای یک ابزار با نام. اگر نبود، ارور واضح می‌دهد."""
    if name not in TOOL_REGISTRY:
        available = ", ".join(TOOL_REGISTRY.keys()) or "(هیچ ابزاری ثبت نشده)"
        raise ValueError(f"ابزار '{name}' پیدا نشد. ابزارهای موجود: {available}")
    return TOOL_REGISTRY[name]["func"](**kwargs)


def tools_brief() -> str:
    """خلاصه متنی ابزارها برای گذاشتن داخل پرامپت ایجنت."""
    if not TOOL_REGISTRY:
        return "(ابزاری ثبت نشده)"
    lines = [f"- {t['name']}: {t['description']}" for t in TOOL_REGISTRY.values()]
    return "\n".join(lines)
