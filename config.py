"""تنظیمات یک‌جای پروژه — هر عددی که بخوای عوض کنی اینجاست."""
import os
from dotenv import load_dotenv

# فایل .env را می‌خواند و متغیرها را در os می‌گذارد
load_dotenv()
# on Streamlit Cloud, read secrets too
import os as _os
if not _os.getenv("OPENAI_API_KEY"):
    try:
        import streamlit as st
        _os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
        _os.environ["OPENAI_BASE_URL"] = st.secrets.get("OPENAI_BASE_URL", "")
        _os.environ["MODEL_NAME"] = st.secrets.get("MODEL_NAME", "gpt-4o-mini")
    except Exception:
        pass

# ---------- مدل هوش مصنوعی ----------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "").strip() or None
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")

# اگر توکن خالی است، همین اول ارور واضح بده نه وسط کار
if not OPENAI_API_KEY or "PLACE_YOUR_TOKEN" in OPENAI_API_KEY:
    raise SystemExit(
        "❌ کلید API تنظیم نشده!\n"
        "فایل .env را باز کن و مقدار OPENAI_API_KEY را بگذار."
    )

# ---------- مسیرهای پروژه ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROMPTS_DIR = os.path.join(BASE_DIR, "prompts")
SKILLS_DIR = os.path.join(BASE_DIR, "skills")
OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
DATA_DIR = os.path.join(BASE_DIR, "data")

# پوشه‌های لازم ساخته شوند
for d in (OUTPUTS_DIR, LOGS_DIR):
    os.makedirs(d, exist_ok=True)

# ---------- تنظیمات مدل ----------
MAX_TOKENS_RESPONSE = 7000      # حداکثر طول هر پاسخ مدل
TEMPERATURE = 0.2               # هرچه کمتر، پاسخ‌های منظم‌تر و کم‌خیال‌تر
REQUEST_TIMEOUT = 120          # ثانیه — سقف انتظار برای هر درخواست به مدل

# ---------- تنظیمات پژوهش ----------
MAX_SEARCH_RESULTS = 5          # هر جستجو چند نتیجه بیاورد
MAX_PAGES_PER_SUBQUESTION = 3   # برای هر زیرسوال چند صفحه بخواند
PAGE_MAX_CHARS = 4000           # هر صفحه بیش از این نبریم به مدل

# ---------- تنظیمات گزارش ----------
MAX_REVIEW_ROUNDS = 2           # حداکثر دور بازبینی قبل از پذیرش گزارش
